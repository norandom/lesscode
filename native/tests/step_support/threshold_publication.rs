//! Reuse a real, sealed repair without running project commands at publication.
use crate::step_support::Repo;
use lesscode_core::specimen_runner::sha256_hex_bytes;
use serde_json::{json, Value};
use std::fs;
use std::path::PathBuf;
use std::process::Command;

const SPEC: &str = ".kiro/specs/share/step.json";
const VERDICT: &str = ".kiro/specs/share/verdict.json";
const LEDGER: &str = ".kiro/steps/ledger.jsonl";

fn captured() -> Repo {
    let source = PathBuf::from(std::env::var_os("SG56_CAPTURE").unwrap());
    assert!(source.join(VERDICT).is_file());
    let root = std::env::temp_dir().join(format!("sg56-publication-{}", std::process::id()));
    fs::create_dir(&root).unwrap();
    let repo = Repo {
        dir: root.join("repo"),
        work: root.join("work"),
    };
    super::run(Command::new("cp").arg("-R").arg(source).arg(&repo.dir)).unwrap();
    repo
}

fn record(repo: &Repo, expected: i32) {
    let (rc, message) = repo.cli(&["record", "--declaration", SPEC], "");
    assert_eq!(rc, Some(expected), "{message}");
    eprintln!("{message}");
}

fn selection(repo: &Repo) -> PathBuf {
    fs::read_dir(repo.dir.join(".git/lesscode/attempts"))
        .unwrap()
        .next()
        .unwrap()
        .unwrap()
        .path()
        .join("expected.json")
}

#[test]
#[ignore = "uses the SG56_CAPTURE directory from reviewed_check_refuses"]
fn record_validates_even_on_retries_and_never_uses_another_selection() {
    let repo = captured();
    let ledger = repo.dir.join(LEDGER);
    let verdict = repo.json(&repo.dir.join(VERDICT));
    let report = &verdict["comparison"];
    let root = repo
        .dir
        .join(".kiro/specs/share/evidence.json.d")
        .join(report["run"].as_str().unwrap());
    let path = selection(&repo);
    let bytes = fs::read(&path).unwrap();
    let mut other: Value = serde_json::from_slice(&bytes).unwrap();
    other["run"] = json!("a".repeat(64));
    fs::write(&path, other.to_string()).unwrap();
    record(&repo, 1);
    fs::write(path, bytes).unwrap();
    let manifest = root.join("manifest.json");
    let clean = fs::read(&manifest).unwrap();
    for change in ["escape", "duplicate", "unknown", "missing"] {
        let mut doc: Value = serde_json::from_slice(&clean).unwrap();
        match change {
            "escape" => doc["artifacts"][0]["path"] = json!("../step.json"),
            "duplicate" => doc["receipts"][0] = doc["receipts"][1].clone(),
            "unknown" => doc["schema"] = json!("step-manifest-v9"),
            _ => {
                doc["artifacts"].as_array_mut().unwrap().pop();
            }
        }
        fs::write(&manifest, serde_json::to_vec_pretty(&doc).unwrap()).unwrap();
        record(&repo, 1);
        assert!(!ledger.exists());
    }
    fs::write(&manifest, clean).unwrap();
    record(&repo, 0);
    let line = fs::read(&ledger).unwrap();
    let row: Value = serde_json::from_slice(&line).unwrap();
    assert_eq!(row["run"], report["run"]);
    assert_eq!(
        row["verdict_sha256"],
        sha256_hex_bytes(&fs::read(repo.dir.join(VERDICT)).unwrap())
    );
    record(&repo, 0);
    fs::write(root.join("exchange/difference.smt2"), "(check-sat)").unwrap();
    record(&repo, 1);
    assert_eq!(fs::read(ledger).unwrap(), line);
}
