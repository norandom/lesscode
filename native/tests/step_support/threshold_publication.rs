//! Reuse a real, sealed repair without running project commands at publication.
use crate::step_support::Repo;
use lesscode_core::specimen_runner::sha256_hex_bytes;
use serde_json::{json, Value};
use std::fs;
use std::path::PathBuf;
use std::process::Command;

pub(super) const SPEC: &str = ".kiro/specs/share/step.json";
pub(super) const VERDICT: &str = ".kiro/specs/share/verdict.json";
pub(super) const LEDGER: &str = ".kiro/steps/ledger.jsonl";

fn captured() -> Repo {
    let source = PathBuf::from(std::env::var_os("SG56_CAPTURE").unwrap());
    assert!(source.join(VERDICT).is_file());
    let root = std::env::temp_dir().join(format!("sg56-publication-{}", std::process::id()));
    fs::create_dir(&root).unwrap();
    let repo = Repo {
        binary: env!("CARGO_BIN_EXE_lesscode-core").into(),
        dir: root.join("repo"),
        work: root.join("work"),
    };
    super::run(Command::new("cp").arg("-R").arg(source).arg(&repo.dir)).unwrap();
    repo
}

pub(super) fn record(repo: &Repo, expected: i32) {
    let (rc, message) = repo.cli(&["record", "--declaration", SPEC], "");
    assert_eq!(rc, Some(expected), "{message}");
    eprintln!("{message}");
}

pub(super) fn selection(repo: &Repo) -> PathBuf {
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

pub(super) fn guard(repo: &Repo, rev: &str, code: i32) {
    let (rc, msg) = repo.cli(&["guard", "--branch", "step/share", "--revision", rev], "");
    assert_eq!(rc, Some(code), "{msg}");
    eprintln!("{msg}");
}

#[test]
#[ignore = "uses the SG56_CAPTURE directory from reviewed_check_refuses"]
fn only_the_evidence_child_passes_even_without_a_checkout() {
    let repo = captured();
    let candidate = repo.git(&["rev-parse", "HEAD"]);
    record(&repo, 0);
    guard(&repo, &candidate, 1);
    let publication = repo.commit(&[], "recorded evidence");
    guard(&repo, &publication, 0);
    // The identical query already exists in the archived pack. Remove
    // the new command receipt's loose object to exercise missing blobs.
    let command = repo
        .dir
        .join(".kiro/specs/share/evidence.json.d")
        .join(
            repo.json(&repo.dir.join(VERDICT))["comparison"]["run"]
                .as_str()
                .unwrap(),
        )
        .join("exchange/difference.command.json");
    let bytes = fs::read(&command).unwrap();
    fs::remove_file(&command).unwrap();
    fs::remove_file(repo.dir.join(VERDICT)).unwrap();
    guard(&repo, &publication, 0);
    let object = repo.git(&[
        "rev-parse",
        &format!(
            "HEAD:{}",
            command.strip_prefix(&repo.dir).unwrap().display()
        ),
    ]);
    let blob = repo
        .dir
        .join(".git/objects")
        .join(&object[..2])
        .join(&object[2..]);
    let saved = fs::read(&blob).unwrap();
    fs::remove_file(&blob).unwrap();
    guard(&repo, &publication, 1);
    fs::write(&blob, saved).unwrap();
    assert_eq!(
        repo.git(&["cat-file", "-s", &object]),
        bytes.len().to_string()
    );
    let tree = repo.git(&["rev-parse", "HEAD^{tree}"]);
    let merge = repo.git(&[
        "commit-tree",
        &tree,
        "-p",
        &candidate,
        "-p",
        "main",
        "-m",
        "merge",
    ]);
    guard(&repo, &merge, 1);
    let late = repo.git(&["commit-tree", &tree, "-p", &publication, "-m", "late"]);
    guard(&repo, &late, 1);
    secondary(&repo, &publication);
}

pub(super) fn secondary(repo: &Repo, rev: &str) {
    let other = repo.dir.with_file_name("other");
    super::run(
        Command::new("git")
            .args(["clone", "--no-local", "--no-checkout"])
            .arg(&repo.dir)
            .arg(&other),
    )
    .unwrap();
    let git = super::run(Command::new("which").arg("git")).unwrap();
    let bin = other.join("bin");
    fs::create_dir(&bin).unwrap();
    std::os::unix::fs::symlink(git.trim(), bin.join("git")).unwrap();
    super::run(
        Command::new("git")
            .arg("-C")
            .arg(&other)
            .args(["branch", "main", "origin/main"]),
    )
    .unwrap();
    let check = |code| {
        let result = Command::new(&repo.binary)
            .args([
                "step",
                "guard",
                "--branch",
                "step/share",
                "--revision",
                rev,
                "--repo",
            ])
            .arg(&other)
            .env("PATH", &bin)
            .output()
            .unwrap();
        assert_eq!(result.status.code(), Some(code), "{result:?}");
        assert!(!other.join(VERDICT).exists());
        assert!(!other.join(SPEC).exists());
    };
    check(1);
    let from = selection(repo);
    let to = other.join(from.strip_prefix(&repo.dir).unwrap());
    fs::create_dir_all(to.parent().unwrap()).unwrap();
    fs::copy(from, &to).unwrap();
    check(0);
    let mut stale: Value = serde_json::from_slice(&fs::read(&to).unwrap()).unwrap();
    stale["run"] = json!("0".repeat(64));
    fs::write(&to, stale.to_string()).unwrap();
    check(1);
}
