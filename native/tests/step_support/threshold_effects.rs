//! Exercise the effect boundary separately from the executable replay.
use super::{recover, run, snapshot, Trial, BASE, FIRST, LITERAL, REPAIR};
use lesscode_core::adapters::rust::threshold::effects::{validate, Coverage, OBSERVATIONS};
use std::fs;
use std::path::Path;
use std::process::Command;

fn fixed(root: &Path) -> Result<Coverage, String> {
    validate(root, "trial-counts-v1", "src/main.rs", "review/project.rs")
}

pub(super) fn project() -> Trial {
    let trial = Trial::new();
    recover(&trial.0).unwrap();
    let repo = trial.0.join("repo");
    run(Command::new("git")
        .current_dir(&repo)
        .args(["checkout", "--detach", BASE]))
    .unwrap();
    fs::create_dir(repo.join("review")).unwrap();
    fs::copy(
        trial.0.join("reviewed/engine/src/domain.rs"),
        repo.join("review/project.rs"),
    )
    .unwrap();
    trial
}

#[test]
fn effects_follow_the_reviewed_caller_even_when_the_verdict_changes() {
    let trial = project();
    let root = trial.0.join("repo");
    let file = root.join("src/measure.rs");
    assert_eq!(
        OBSERVATIONS,
        [
            "requests",
            "judgments",
            "counts",
            "stop",
            "verdict",
            "explanation",
            "text",
            "json",
            "exit",
            "stderr"
        ]
    );
    for revision in [
        BASE,
        FIRST,
        LITERAL,
        "c402bdc821d340af95aa99dd91fe7713eaf24d4d",
        REPAIR,
    ] {
        fs::write(&file, snapshot(&trial.0, revision)).unwrap();
        let coverage = fixed(&root).unwrap();
        check_regions(&coverage, &file);
        let verdict = coverage.model.verdict(&[1, 0, 0, 1, 1]).unwrap();
        assert_eq!(
            verdict,
            if matches!(revision, FIRST | LITERAL) {
                "NoVerdict"
            } else {
                "GoodEnoughSoFar"
            }
        );
    }
    for change in ["write", "call", "branch", "early"] {
        let rev = fs::read_to_string(trial.0.join(format!("reviewed/a/{change}.rev"))).unwrap();
        fs::write(&file, snapshot(&trial.0, rev.trim())).unwrap();
        let error = fixed(&root).unwrap_err();
        assert!(error.contains("src/measure.rs:103"), "{change}: {error}");
        assert!(error.contains("uncovered effect") && error.contains("stderr"));
    }
}

fn check_regions(coverage: &Coverage, file: &Path) {
    let data = fs::read(file).unwrap();
    let receipt = serde_json::to_value(coverage).unwrap();
    assert_eq!(receipt["observer"], "trial-counts-v1");
    let modeled = receipt["modeled"].as_array().unwrap();
    assert_eq!(modeled.len(), 2);
    let fixed = receipt["invariants"].as_array().unwrap();
    let mut spans: Vec<_> = fixed
        .iter()
        .chain(modeled)
        .filter(|r| r["path"] == "src/measure.rs")
        .collect();
    spans.sort_by_key(|r| r["bytes"]["start"].as_u64().unwrap());
    let mut next = 0;
    for r in spans {
        let range: std::ops::Range<usize> = serde_json::from_value(r["bytes"].clone()).unwrap();
        assert_eq!(range.start, next);
        next = range.end;
        assert_eq!(
            r["sha256"],
            lesscode_core::specimen_runner::sha256_hex_bytes(&data[range])
        );
    }
    assert_eq!(next, data.len());
}

#[test]
fn effects_cover_the_fixed_sources_build_and_report() {
    use lesscode_core::adapters::rust::threshold::effects::SOURCES;
    let trial = project();
    let root = trial.0.join("repo");
    let file = root.join("src/measure.rs");
    let original = fs::read_to_string(&file).unwrap();
    for (before, after) in [
        ("counts.calls += 1", "counts.calls += 2"),
        ("set.tasks.is_empty()", "false"),
        (
            "Outcome::Rejected { .. } => ran += 1",
            "Outcome::Rejected { .. } => break",
        ),
        ("EXIT_ANSWERED,", "EXIT_FAILED,"),
        ("good enough direct", "direct!"),
        (
            "counts.not_run = trials - ran;",
            "eprintln!(\"trace\"); counts.not_run = trials - ran;",
        ),
    ] {
        let changed = original.replace(before, after);
        assert_ne!(original, changed);
        fs::write(&file, changed).unwrap();
        let gap = fixed(&root).unwrap_err();
        assert!(gap.contains("src/measure.rs"), "{before}: {gap}");
    }
    fs::write(&file, original).unwrap();
    for path in SOURCES
        .into_iter()
        .chain(["Cargo.toml", "Cargo.lock", "review/project.rs"])
    {
        let file = root.join(path);
        let bytes = fs::read(&file).unwrap();
        fs::write(&file, b"changed").unwrap();
        let gap = fixed(&root).unwrap_err();
        assert!(gap.contains(path), "{path}: {gap}");
        fs::write(file, bytes).unwrap();
    }
    for path in ["build.rs", "src/added.rs", ".cargo/config.toml"] {
        let file = root.join(path);
        fs::create_dir_all(file.parent().unwrap()).unwrap();
        fs::write(&file, "").unwrap();
        assert!(fixed(&root).is_err(), "{path}");
        fs::remove_file(file).unwrap();
    }
    fs::remove_dir(root.join(".cargo")).unwrap();
    assert!(fixed(&root).is_ok());
    assert!(validate(&root, "trial-counts-v2", "src/main.rs", "review/project.rs").is_err());
    fs::rename(root.join("src"), trial.0.join("external")).unwrap();
    std::os::unix::fs::symlink(trial.0.join("external"), root.join("src")).unwrap();
    assert!(fixed(&root).unwrap_err().contains("src"));
}

#[test]
fn effects_preserve_record_order_types_and_diagnostic_bytes() {
    use lesscode_core::adapters::rust::threshold::effects::Record;
    let oracle = super::oracle::Model::Original;
    let decode = |row: &serde_json::Value| Record::decode(&serde_json::to_vec(row).unwrap(), &[]);
    let script = crate::domain::predict(&oracle, &[6, 0]);
    let record = decode(&script).unwrap();
    assert_eq!(record.stop(), Some(6));
    let bytes = serde_json::to_vec(&script).unwrap();
    let diagnostic = Record::decode(&bytes, b"warning\xff\n").unwrap();
    assert_ne!(record, diagnostic);
    assert_eq!(diagnostic.stderr, b"warning\xff\n");
    for slot in [0, 1] {
        let mut reordered = script.clone();
        reordered[slot].as_array_mut().unwrap().swap(0, 1);
        assert_ne!(record, decode(&reordered).unwrap());
    }
    let report = crate::domain::predict(&oracle, &[1, 0, 1, 1, 0]);
    assert_eq!(decode(&report).unwrap().stop(), None);
    let mut broken = report.clone();
    broken[4].as_object_mut().unwrap().remove("why");
    assert!(decode(&broken).is_err());
    let mut broken = report;
    broken[2] = "0".into();
    assert!(decode(&broken).is_err());
    let mut broken = script;
    broken[0][0]["max_output_tokens"] = (-1).into();
    assert!(decode(&broken).is_err());
}
