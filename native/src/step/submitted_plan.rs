//! Reconstruct the required check from Git. The plan's local output path
//! can be anywhere outside the project. Bind it to the ordinary run too.
use super::*;
use crate::step::revisions::{is_ancestor, resolve};
use crate::step::trees::tree;
use std::path::PathBuf;

pub(super) fn baseline(
    c: &Context,
    review: &Review,
    inputs: BTreeMap<String, Value>,
    planned: &str,
    workers: Option<usize>,
) -> Result<Value, String> {
    let d = &c.declaration;
    let run = d.run_config_json(Path::new("source"), &d.focus)?;
    let config = d.run_config(Path::new("source"), &d.focus)?;
    let declaration = blob(&c.repo, &c.step_tree[&c.path])?;
    Ok(json!({
        "schema":1,"base":c.revisions.base,"step_commit":planned,
        "declaration":c.path,"declaration_sha256":sha256_hex_bytes(&declaration),
        "review": review, "inputs": inputs, "run":run,"workers":config.parallel(workers),
        "timeout_seconds":{"floor":config.timeout_floor_s,"ceiling":config.timeout_ceiling_s,
            "factor":config.timeout_factor},
    }))
}

fn read(path: &Path) -> Result<Vec<u8>, String> {
    fs::read(path).map_err(|e| format!("{}: {e}", path.display()))
}

fn parse(bytes: &[u8]) -> Result<Value, String> {
    serde_json::from_slice(bytes).map_err(|e| e.to_string())
}

pub(in crate::step) fn remember(args: &PlanArgs) -> Result<(), String> {
    let work = args.work.parent().ok_or("missing plan directory")?;
    let path = args.out.canonicalize().map_err(|e| e.to_string())?;
    let selection = json!({
        "path":path, "plan":sha256_hex_bytes(&read(&path)?),
        "run":sha256_hex_bytes(&read(&args.work.join("plan-run.json"))?)
    });
    emit_json(&selection, Some(&work.join("submission.json")))
}

fn submission(work: &Path, required: &Value) -> Result<PathBuf, String> {
    let selection = parse(&read(&work.join("submission.json"))?)?;
    let path = Path::new(selection["path"].as_str().ok_or("missing plan output")?);
    let bytes = read(path)?;
    let run = work.join("faults/plan-run.json");
    if selection["plan"] != sha256_hex_bytes(&bytes)
        || selection["run"] != sha256_hex_bytes(&read(&run)?)
    {
        return Err("plan or fault receipt changed".into());
    }
    let plan = parse(&bytes)?;
    if plan["receipt"] != "step-plan-v2"
        || plan["obligation"] != *required
        || plan["run"] != run.to_string_lossy().replace('\\', "/")
    {
        return Err("wrong plan or obligation".into());
    }
    let preflight = &plan["preflight"];
    let solver = &preflight["solver"];
    if plan["incomplete"] != false
        || preflight["status"] != "verified"
        || solver["sha256"] != required["solver"]["sha256"]
        || solver["version"] != required["solver"]["version"]
    {
        return Err("incomplete plan or unverified solver".into());
    }
    Ok(PathBuf::from(
        solver["path"].as_str().ok_or("missing solver path")?,
    ))
}

fn planned_revision(c: &Context, saved: &Value) -> Result<String, String> {
    let p = saved["step_commit"]
        .as_str()
        .ok_or("missing planned revision")?;
    if resolve(&c.repo, p)? != p
        || !is_ancestor(&c.repo, &c.revisions.base, p)?
        || !is_ancestor(&c.repo, p, &c.revisions.step)?
        || tree(&c.repo, p)?.get(&c.path) != c.step_tree.get(&c.path)
    {
        return Err("stale planned revision or declaration".into());
    }
    Ok(p.to_owned())
}

fn compare_entries(c: &Context, old: &Entry, file: &Entry, new: &Entry) -> Result<(), String> {
    let name = &file.path;
    if old.hash != file.hash
        || old.mode != file.mode
        || new.mode != file.mode
        || (new.hash != file.hash && !c.declaration.scope.contains(name))
    {
        return Err(format!("{name}: changed fixed input or mode"));
    }
    Ok(())
}

fn inputs(
    c: &Context,
    selected_paths: &BTreeSet<String>,
    planned: &str,
    work: &Path,
    pinned: bool,
) -> Result<BTreeMap<String, Value>, String> {
    let base = selected(c, &c.revisions.base, selected_paths)?;
    let original = selected(c, planned, selected_paths)?;
    let base = if pinned {
        protected::with_tests(c, base, &original)
    } else {
        base
    };
    let candidate = selected(c, &c.revisions.step, selected_paths)?;
    let repo = c.repo.canonicalize().map_err(|e| e.to_string())?;
    if original.keys().ne(base.keys()) || candidate.keys().ne(original.keys()) {
        return Err("added or deleted comparison input".into());
    }
    for path in selected_paths {
        inspect(&c.repo, path, &candidate)?;
        inspect(&work.join("source"), path, &original)?;
    }
    let mut inputs = BTreeMap::new();
    for (name, file) in &original {
        let new = &candidate[name];
        compare_entries(c, &base[name], file, new)?;
        let bytes = blob(&c.repo, &file.hash)?;
        if !matches_disk(&work.join("source").join(name), file, &bytes)
            || !matches_disk(&repo.join(name), new, &blob(&c.repo, &new.hash)?)
        {
            return Err(format!("{name}: stale source or working copy"));
        }
        inputs.insert(
            name.clone(),
            json!({"mode":file.mode,"sha256":sha256_hex_bytes(&bytes)}),
        );
    }
    Ok(inputs)
}

pub(in crate::step) struct Submitted {
    pub solver: PathBuf,
    pub protection: Value,
}

pub(in crate::step) fn verify(
    c: &Context,
    work: &Path,
    workers: Option<usize>,
    digest: Option<&str>,
) -> Result<Submitted, String> {
    mapping(c)?;
    let work = std::path::absolute(work).map_err(|e| e.to_string())?;
    check_separate(&c.repo, &work)?;
    let bytes = read(&work.join("obligation.json"))?;
    if Some(sha256_hex_bytes(&bytes).as_str()) != digest {
        return Err("obligation changed during check".into());
    }
    let saved = read(&work.join("baseline.json"))?;
    let snapshot = parse(&saved)?;
    let protection = &snapshot["protection"];
    let planned = planned_revision(c, &snapshot)?;
    let pinned = !protection.is_null();
    if pinned {
        protected::verify(c, &work, &planned, protection)?;
    }
    let review = Review::select(c)?.ok_or("missing review")?;
    let files = inputs(c, &roots(c, &review)?, &planned, &work, pinned)?;
    let mut expected = baseline(c, &review, files, &planned, workers)?;
    if pinned {
        expected["protection"] = protection.clone();
    }
    if encoded(&expected)? != saved || encoded(&expected["run"])? != read(&work.join("run.json"))? {
        return Err("baseline or run configuration changed".into());
    }
    let required = assess(&work, &expected, &review, c)?;
    if encoded(&required)? != bytes {
        return Err("required obligation differs from recomputed plan".into());
    }
    if required["effects"].is_null() {
        return Err(format!("uncovered plan: {}", required["pairs"]));
    }
    Ok(Submitted {
        solver: submission(&work, &required)?,
        protection: protection.clone(),
    })
}
