//! Freeze the reviewed project inputs before executing any project command.
use super::context::Context;
use super::declaration::{inside, Review, POLICY};
use super::plan::PlanArgs;
use super::revisions::{blob, entries, write_entries, Entry};
use crate::adapters::driver::{cli::emit_json, workspace::check_separate};
use crate::specimen_runner::sha256_hex_bytes;
use serde_json::{json, Value};
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::Path;

fn mapping(c: &Context) -> Result<(), String> {
    let mut matches = Vec::new();
    for (path, hash) in &c.step_tree {
        if !path.starts_with(".kiro/specs/") || !path.ends_with("/step.json") {
            continue;
        }
        let bytes = blob(&c.repo, hash)?;
        let value: Value = serde_json::from_slice(&bytes).map_err(|e| format!("{path}: {e}"))?;
        if value["branch"] == c.declaration.branch {
            matches.push(path);
        }
    }
    if matches != [&c.path] {
        return Err(format!(
            "ambiguous or missing step for {}",
            c.declaration.branch
        ));
    }
    Ok(())
}

fn roots(c: &Context, review: &Review) -> Result<BTreeSet<String>, String> {
    let d = &c.declaration;
    let mut paths = BTreeSet::from([POLICY.to_owned()]);
    for path in review
        .sources
        .iter()
        .chain(&review.build_inputs)
        .chain(&d.test_paths)
        .chain(&d.scope)
        .chain(&d.frame_spec)
        .chain([&review.observer_source, &review.projection])
    {
        let path = path.trim_end_matches('/');
        if !inside(path) || path.split('/').any(|p| p == "." || p.is_empty()) {
            return Err(format!("invalid input path {path}"));
        }
        paths.insert(path.to_owned());
    }
    for file in d
        .scope
        .iter()
        .chain(&d.frame_spec)
        .chain([&review.observer_source, &review.projection])
    {
        if !c.base_tree.contains_key(file) {
            return Err(format!("{file} missing from the base"));
        }
    }
    Ok(paths)
}

type Files = BTreeMap<String, Entry>;

fn selected(c: &Context, rev: &str, paths: &BTreeSet<String>) -> Result<Files, String> {
    let mut files = Files::new();
    for entry in entries(&c.repo, rev, "")? {
        if !paths.iter().any(|p| Path::new(&entry.path).starts_with(p)) {
            continue;
        }
        if !entry.is_plain_file() {
            return Err(format!("{} is not a plain file", entry.path));
        }
        files.insert(entry.path.clone(), entry);
    }
    Ok(files)
}

fn inspect(repo: &Path, path: &str, expected: &Files) -> Result<(), String> {
    let full = repo.join(path);
    let error = |e| format!("{path}: {e}");
    let info = full.symlink_metadata().map_err(error)?;
    if info.is_dir() {
        for entry in fs::read_dir(full).map_err(error)? {
            let name = entry.map_err(error)?.file_name();
            inspect(
                repo,
                &format!("{path}/{}", name.to_str().ok_or("non-UTF8 input")?),
                expected,
            )?;
        }
    } else if !info.is_file() || !expected.contains_key(path) {
        return Err(format!("unexpected input {path}"));
    }
    Ok(())
}

fn matches_disk(path: &Path, _file: &Entry, bytes: &[u8]) -> bool {
    if path.canonicalize().as_deref().ok() != Some(path) {
        return false;
    }
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        let executable = path
            .metadata()
            .is_ok_and(|m| m.permissions().mode() & 0o100 != 0);
        if executable != (_file.mode == "100755") {
            return false;
        }
    }
    fs::read(path).as_deref().ok() == Some(bytes)
}

fn freeze(
    c: &Context,
    paths: &BTreeSet<String>,
) -> Result<(Files, BTreeMap<String, Value>), String> {
    let base = selected(c, &c.revisions.base, paths)?;
    let mut step = selected(c, &c.revisions.step, paths)?;
    for path in paths {
        if !base.keys().any(|p| Path::new(p).starts_with(path)) {
            return Err(format!("{path} missing from base"));
        }
        inspect(&c.repo, path, &base)?;
    }
    let mut inputs = BTreeMap::new();
    for (path, file) in &base {
        let same = step
            .remove(path)
            .is_some_and(|s| s.hash == file.hash && s.mode == file.mode);
        let bytes = blob(&c.repo, &file.hash)?;
        let disk = c.repo.join(path);
        if !same || !matches_disk(&disk, file, &bytes) {
            return Err(format!("{path} differs from the base"));
        }
        inputs.insert(
            path.clone(),
            json!({"mode":file.mode,"sha256":sha256_hex_bytes(&bytes)}),
        );
    }
    if let Some(path) = step.keys().next() {
        return Err(format!("added input {path}"));
    }
    Ok((base, inputs))
}

fn destinations(args: &PlanArgs, repo: &Path, work: &Path) -> Result<(), String> {
    check_separate(repo, work)?;
    if work.exists() {
        return Err(format!(
            "use a fresh --work directory outside {}",
            repo.display()
        ));
    }
    for dest in Some(args.out.clone())
        .into_iter()
        .chain(super::plan_show::place_of(&args.show, &args.out)?)
    {
        check_separate(repo, &dest)?;
        let dest = std::path::absolute(dest).map_err(|e| e.to_string())?;
        if ["source", "faults", "baseline.json", "run.json"]
            .iter()
            .any(|name| dest.starts_with(work.join(name)))
        {
            return Err("plan output overlaps its inputs or evidence".into());
        }
    }
    Ok(())
}

pub(super) fn prepare(args: &mut PlanArgs, path: &str) -> Result<(), String> {
    if !inside(path) {
        return Err(format!("invalid declaration path {path}"));
    }
    let repo = args.repo.canonicalize().map_err(|e| e.to_string())?;
    let work = std::path::absolute(&args.work).map_err(|e| e.to_string())?;
    destinations(args, &repo, &work)?;
    let c = Context::open(&repo, path)?;
    mapping(&c)?;
    let review = Review::select(&c)?;
    let (files, inputs) = freeze(&c, &roots(&c, &review)?)?;
    let d = &c.declaration;
    let source = work.join("source");
    let run = d.run_config_json(Path::new("source"), &d.focus)?;
    let config = d.run_config(&source, &d.focus)?;
    let baseline = json!({
        "schema":1,"base":c.revisions.base,"step_commit":c.revisions.step,
        "declaration":path,"declaration_sha256":sha256_hex_bytes(&blob(&repo,&c.step_tree[path])?),
        "review": review, "inputs": inputs, "run":run,"workers":config.parallel(args.workers),
        "timeout_seconds":{"floor":config.timeout_floor_s,"ceiling":config.timeout_ceiling_s,
            "factor":config.timeout_factor},
    });
    write_entries(&repo, files.into_values().collect(), "", &source)?;
    emit_json(&baseline, Some(&work.join("baseline.json")))?;
    let config = work.join("run.json");
    emit_json(&run, Some(&config))?;
    args.config = Some(config);
    args.work = work.join("faults");
    args.frame_spec = d.frame_spec.as_ref().map(|p| source.join(p));
    Ok(())
}
