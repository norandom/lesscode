//! Freeze the reviewed project inputs before executing any project command.
use super::context::Context;
use super::declaration::{inside, Pair, Review, POLICY};
use super::plan::PlanArgs;
use super::revisions::{blob, entries, write_entries, Entry};
use crate::adapters::driver::{cli::emit_json, workspace::check_separate};
use crate::adapters::trial_thresholds::LANGUAGE;
use crate::specimen_runner::sha256_hex_bytes;
use serde_json::{json, Value};
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::Path;

#[path = "protected_retry.rs"]
mod protected;
#[path = "submitted_plan.rs"]
mod submitted;
pub(super) use submitted::{remember, verify};

pub(super) fn mapping(c: &Context) -> Result<(), String> {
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

pub(super) fn roots(c: &Context, review: &Review) -> Result<BTreeSet<String>, String> {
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
    pinned: bool,
) -> Result<(Files, BTreeMap<String, Value>), String> {
    let base = selected(c, &c.revisions.base, paths)?;
    let mut step = selected(c, &c.revisions.step, paths)?;
    let base = if pinned {
        protected::with_tests(c, base, &step)
    } else {
        base
    };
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

pub(super) fn destinations(args: &PlanArgs, repo: &Path, work: &Path) -> Result<(), String> {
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
        if [
            "source",
            "faults",
            "solver",
            "baseline.json",
            "run.json",
            "obligation.json",
            "submission.json",
            "attempts",
            "pin.json",
            "pin-control",
        ]
        .iter()
        .any(|name| dest.starts_with(work.join(name)))
        {
            return Err("plan output overlaps its inputs or evidence".into());
        }
    }
    Ok(())
}

pub(super) fn prepare(args: &mut PlanArgs, path: &str) -> Result<Value, String> {
    if !inside(path) {
        return Err(format!("invalid declaration path {path}"));
    }
    let repo = args.repo.canonicalize().map_err(|e| e.to_string())?;
    let work = std::path::absolute(&args.work).map_err(|e| e.to_string())?;
    destinations(args, &repo, &work)?;
    let c = Context::open(&repo, path)?;
    mapping(&c)?;
    let review = Review::select(&c)?.ok_or("no reviewed observer for this step")?;
    let pin = protected::prepare(&c, args)?;
    let (files, inputs) = freeze(&c, &roots(&c, &review)?, pin.is_some())?;
    let source = work.join("source");
    let mut baseline = submitted::baseline(&c, &review, inputs, &c.revisions.step, args.workers)?;
    write_entries(&repo, files.into_values().collect(), "", &source)?;
    if let Some(identity) = pin {
        crate::adapters::trial_thresholds::eligibility(&source, &baseline)?;
        baseline["protection"] =
            protected::prove(&c, &work, identity, args.minimized_input.as_deref())?;
    }
    let obligation = assess(&work, &baseline, &review, &c)?;
    fs::write(work.join("baseline.json"), encoded(&baseline)?).map_err(|e| e.to_string())?;
    emit_json(&obligation, Some(&work.join("obligation.json")))?;
    let config = work.join("run.json");
    emit_json(&baseline["run"], Some(&config))?;
    args.config = Some(config);
    args.work = work.join("faults");
    args.frame_spec = c.declaration.frame_spec.as_ref().map(|p| source.join(p));
    Ok(obligation)
}

fn assess(work: &Path, baseline: &Value, review: &Review, c: &Context) -> Result<Value, String> {
    let effects = crate::adapters::trial_thresholds::eligibility(&work.join("source"), baseline);
    let pairs = classify(
        &review.pairs,
        &baseline["inputs"],
        &c.declaration.language,
        |_| effects.as_ref().map(|_| ()).map_err(String::as_str),
    )?;
    required(baseline, pairs, effects.ok())
}

pub(super) fn classify<'a>(
    pairs: &[Pair],
    files: &Value,
    language: &str,
    derive: impl Fn(&Pair) -> Result<(), &'a str>,
) -> Result<Vec<Value>, String> {
    let mut inventory = Vec::new();
    for pair in pairs {
        if files.get(&pair.location).is_none()
            || pair.component.is_empty()
            || pair.observations.is_empty()
            || pair.observations.iter().any(String::is_empty)
        {
            return Err(format!("invalid reviewed pair at {}", pair.location));
        }
        let (coverage, reason) = if pair.language != LANGUAGE || language != LANGUAGE {
            ("unsupported", "outside the reviewed threshold adapter")
        } else if pair.crossing {
            ("partial", "unverified component crossing")
        } else {
            match derive(pair) {
                Ok(()) => ("covered", "verified threshold and effect boundary"),
                Err(gap) => ("partial", gap),
            }
        };
        let mut row = json!(pair);
        row["coverage"] = json!(coverage);
        row["reason"] = json!(reason);
        inventory.push(row);
    }
    Ok(inventory)
}

fn encoded(value: &Value) -> Result<Vec<u8>, String> {
    serde_json::to_vec_pretty(value).map_err(|e| e.to_string())
}

pub(super) fn required(
    baseline: &Value,
    pairs: Vec<Value>,
    effects: Option<Value>,
) -> Result<Value, String> {
    let bytes = encoded(baseline)?;
    let mut required = super::plan::required(&sha256_hex_bytes(&bytes), pairs);
    required["effects"] = json!(effects);
    if let Some(pin) = baseline.get("protection") {
        required["protection"] = pin.clone();
    }
    Ok(required)
}

#[cfg(test)]
#[cfg(all(target_os = "linux", target_arch = "x86_64"))]
mod tests {
    use super::*;
    use crate::adapters::driver::solver::Solver;

    #[test]
    fn covered_fixture_stays_required_when_solver_missing() {
        let path = "source.rs".to_owned();
        let files = json!({"source.rs":{}});
        let pair = |language: &str, crossing| Pair {
            location: path.clone(),
            component: "fixture".into(),
            language: language.into(),
            crossing,
            observations: vec!["exit".into()],
        };
        let selected = [
            pair(LANGUAGE, false),
            pair("other", false),
            pair(LANGUAGE, true),
        ];
        let inventory = classify(&selected, &files, LANGUAGE, |p| {
            assert_eq!(p.language, LANGUAGE);
            assert!(!p.crossing);
            Ok(())
        })
        .unwrap();
        let work = std::env::temp_dir().join(format!("required-{}", std::process::id()));
        fs::create_dir(&work).unwrap();
        let plan = required(&json!({"base":"fixture"}), inventory, None).unwrap();
        emit_json(&plan, Some(&work.join("obligation.json"))).unwrap();
        let read = || fs::read(work.join("obligation.json")).unwrap();
        let before = read();
        assert!(Solver::preflight(&work.join("missing"), &work).is_err());
        assert_eq!(read(), before);
        assert_eq!(serde_json::from_slice::<Value>(&before).unwrap(), plan);
        assert_eq!(plan["required"], true);
        assert_eq!(plan["pairs"][0]["coverage"], "covered");
        assert_eq!(plan["pairs"][1]["coverage"], "unsupported");
        assert_eq!(plan["pairs"][2]["coverage"], "partial");
        fs::remove_dir_all(work).unwrap();
    }
}
