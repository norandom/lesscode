//! Reopen each installed check at its exact pre-append boundary. Never derive
//! the trusted selection from the evidence under test.
use super::installed::{install, output};
use super::publication::{guard, record, selection, LEDGER, SPEC, VERDICT};
use crate::step_support::Repo;
use lesscode_core::specimen_runner::sha256_hex_bytes;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;

pub(super) fn unpack(name: &str, dir: &Path) {
    fs::create_dir_all(dir).unwrap();
    super::run(
        Command::new("tar")
            .arg("-xzf")
            .arg(output().join(format!("{name}.tar.gz")))
            .current_dir(dir),
    )
    .unwrap();
}

fn ledger(repo: &Repo) -> Option<Vec<u8>> {
    let path = repo.dir.join(LEDGER);
    path.try_exists().unwrap().then(|| fs::read(path).unwrap())
}

#[derive(Default)]
struct Matrix(Vec<String>);

impl Matrix {
    fn refuse(&mut self, repo: &Repo, label: &str, revision: Option<&str>) {
        let args = match revision {
            Some(commit) => vec!["guard", "--branch", "step/share", "--revision", commit],
            None => vec!["record", "--declaration", SPEC],
        };
        let before = ledger(repo);
        let (code, msg) = repo.cli(&args, "");
        assert_eq!(code, Some(1), "{label} {args:?}: {msg}");
        let reason = if revision.is_some() {
            "step/share: refused: "
        } else {
            "step share: not recorded: "
        };
        assert!(
            msg.starts_with(reason) && !msg.trim_end().ends_with(':'),
            "{msg}"
        );
        assert_eq!(ledger(repo), before, "{label}");
        let digest = before
            .as_deref()
            .map(sha256_hex_bytes)
            .unwrap_or_else(|| "absent".into());
        let row = format!("{} {label} {digest} {}", args[0], msg.trim());
        println!("{row}");
        self.0.push(row);
    }

    fn both(&mut self, repo: &Repo, label: &str, revision: &str) {
        assert!(ledger(repo).is_some());
        self.refuse(repo, label, None);
        self.refuse(repo, label, Some(revision));
    }

    fn alter(&mut self, repo: &Repo, label: &str, path: &Path, replacement: Option<&[u8]>) {
        let clean = fs::read(path).unwrap();
        if let Some(data) = replacement {
            assert_ne!(data, clean);
            fs::write(path, data).unwrap();
        } else {
            fs::remove_file(path).unwrap();
        }
        if ledger(repo).is_none() {
            self.refuse(repo, label, None);
        } else {
            let revision = snapshot(repo, label);
            self.both(repo, label, &revision);
        }
        fs::write(path, clean).unwrap();
    }
}

fn snapshot(repo: &Repo, label: &str) -> String {
    repo.git(&["add", "-A"]);
    let tree = repo.git(&["write-tree"]);
    repo.git(&["commit-tree", &tree, "-p", "HEAD", "-m", label])
}

fn pre_append(matrix: &mut Matrix, repo: &Repo, name: &str, query: &[u8]) -> PathBuf {
    unpack(name, &repo.dir);
    let selected = repo.json(&selection(repo));
    let root = repo
        .dir
        .join(".kiro/specs/share/evidence.json.d")
        .join(selected["run"].as_str().unwrap());
    assert!(ledger(repo).is_none());
    matrix.alter(
        repo,
        &format!("{name}-receipt"),
        &root.join("manifest.json"),
        None,
    );
    matrix.alter(
        repo,
        &format!("{name}-query"),
        &root.join("exchange/difference.smt2"),
        Some(query),
    );
    record(repo, 0);
    assert_eq!(
        ledger(repo).unwrap(),
        fs::read(output().join(format!("{name}.jsonl"))).unwrap()
    );
    guard(repo, &snapshot(repo, name), 0);
    root
}

fn challenge(matrix: &mut Matrix, repo: &Repo, root: &Path, fault: &Path, old: &[u8]) {
    let exchange = root.join("exchange");
    let answer = exchange.join("difference.txt");
    matrix.alter(repo, "missing", &answer, None);
    matrix.alter(repo, "altered", &answer, Some(b"sat\n"));
    let query = fs::read(fault.join("exchange/difference.smt2")).unwrap();
    matrix.alter(
        repo,
        "substituted",
        &exchange.join("difference.smt2"),
        Some(&query),
    );
    matrix.alter(repo, "stale", &root.join("manifest.json"), Some(old));
    let receipt = fs::read(fault.join("exchange/solution.json")).unwrap();
    matrix.alter(
        repo,
        "fault",
        &exchange.join("solution.json"),
        Some(&receipt),
    );
    let capture = fs::read(fault.join("exchange/calibration.json")).unwrap();
    matrix.alter(
        repo,
        "capture",
        &exchange.join("calibration.json"),
        Some(&capture),
    );
}

fn stale_attempts(matrix: &mut Matrix, repo: &Repo) {
    let clean = snapshot(repo, "clean");
    repo.git(&["branch", "evidence", &clean]);
    super::publication::secondary(repo, &clean);
    let previous = repo.git(&["rev-parse", "repair"]);
    assert_eq!(
        repo.git(&["rev-parse", "repair^"]),
        repo.git(&["rev-parse", "HEAD"])
    );
    repo.git(&["read-tree", "--reset", "-u", &previous]);
    assert_ne!(
        repo.json(&selection(repo))["run"],
        repo.json(&repo.dir.join(VERDICT))["comparison"]["run"]
    );
    matrix.both(repo, "previous", &previous);
    repo.git(&["read-tree", "--reset", "-u", &clean]);
    record(repo, 0);
    guard(repo, &clean, 0);
    // Stop after revocation, before opening the next work directory.
    let before = ledger(repo);
    let (rc, _, err) = repo.step("check", "share", &["--retain-reason", " "]);
    assert_eq!(rc, Some(3), "{err}");
    assert!(err.contains("--retain-reason"));
    assert_eq!(repo.json(&selection(repo))["status"], "incomplete");
    assert_eq!(ledger(repo), before);
    matrix.both(repo, "interrupted", &clean);
}

#[test]
#[ignore = "requires both fresh installed attempts and the installed fault"]
fn publication_matrix() {
    let trial = super::Trial::new();
    let fault = trial.0.join("fault");
    unpack("fault", &fault);
    let binary = install(&trial.0);
    let open = |name: &str| Repo {
        binary: binary.clone(),
        dir: trial.0.join(name).join("repo"),
        work: trial.0.join(name).join("work"),
    };
    let query = fs::read(fault.join("exchange/difference.smt2")).unwrap();
    let mut matrix = Matrix::default();
    let first = open("first");
    let old = pre_append(&mut matrix, &first, "repair", &query);
    let manifest = fs::read(old.join("manifest.json")).unwrap();
    let repo = open("second");
    let root = pre_append(&mut matrix, &repo, "repeat", &query);
    challenge(&mut matrix, &repo, &root, &fault, &manifest);
    stale_attempts(&mut matrix, &repo);
    assert_eq!(matrix.0.len(), 20);
    assert_eq!(
        matrix
            .0
            .iter()
            .filter(|row| row.starts_with("record "))
            .count(),
        12
    );
    fs::write(
        output().join("refusals.log"),
        format!("{}\n", matrix.0.join("\n")),
    )
    .unwrap();
}
