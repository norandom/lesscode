//! Test-only inputs. Neither the frozen project nor its observer ships with the CLI.
use super::{effects, snapshot, verify_full_snapshot, BASE, FIRST, LITERAL, PIN, REPAIR};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;

pub(super) fn output() -> PathBuf {
    PathBuf::from(std::env::var_os("SG56_OUT").expect("fresh SG56_OUT"))
}

fn measure(project: &Path, label: &str, passes: u32, fails: bool) {
    let result = Command::new("timeout")
        .current_dir(project)
        .env("CARGO_PROFILE_DEV_DEBUG", "0")
        .env("CARGO_PROFILE_TEST_DEBUG", "0")
        .args([
            "600",
            "cargo",
            "nextest",
            "run",
            "--locked",
            "--offline",
            "--test",
            "measure",
            "--no-fail-fast",
            "-j",
            "5",
        ])
        .output()
        .unwrap();
    let log = [result.stdout, result.stderr].concat();
    fs::write(output().join(format!("{label}.log")), &log).unwrap();
    let text = String::from_utf8_lossy(&log);
    let summary = text
        .lines()
        .find(|line| line.contains("Summary"))
        .expect(&text);
    println!("{label} {summary}");
    let expected = if fails {
        let failures = if label.starts_with("fixture-") {
            assert!(
                text.lines()
                    .any(|l| l.contains("FAIL ") && l.contains("the_observer_is_quiet_")),
                "{text}"
            );
            2
        } else {
            1
        };
        assert!(
            text.lines()
                .any(|line| line.contains("FAIL ") && line.contains("one_completed_trial_")),
            "{text}"
        );
        format!(
            "{} tests run: {passes} passed, {failures} failed, 0 skipped",
            passes + failures
        )
    } else {
        format!("{passes} tests run: {passes} passed, 0 skipped")
    };
    assert_eq!(
        result.status.code(),
        Some(if fails { 100 } else { 0 }),
        "{text}"
    );
    assert!(summary.contains(&expected), "{text}");
}

#[test]
#[ignore = "requires a fresh full project and the locked offline registry"]
fn reviewed_suites() {
    let full = PathBuf::from(std::env::var_os("SG56_FULL").expect("SG56_FULL"));
    verify_full_snapshot(&full);
    let model = full.join("model");
    let trial = effects::project();
    let fixture = trial.0.join("repo");
    let original = snapshot(&trial.0, BASE);
    let source = model.join("src/measure.rs");
    assert_eq!(fs::read_to_string(&source).unwrap(), original);
    let tests = model.join("tests/measure.rs");
    let initial = fs::read_to_string(&tests).unwrap();
    let reviewed = super::run(
        Command::new("git")
            .current_dir(&fixture)
            .args(["show", &format!("{PIN}:tests/measure.rs")]),
    )
    .unwrap();
    let added = reviewed
        .strip_prefix(&fs::read_to_string(fixture.join("tests/measure.rs")).unwrap())
        .unwrap();
    let (regression, _) = added
        .split_once("#[test]\nfn the_observer_is_quiet")
        .unwrap();
    // An extracted Git archive can predate a prior build in this workspace.
    fs::write(&source, &original).unwrap();
    fs::write(&tests, &initial).unwrap();
    measure(&model, "original", 18, false);
    for (name, revision) in [("first", FIRST), ("literal", LITERAL)] {
        fs::write(&source, snapshot(&trial.0, revision)).unwrap();
        measure(&model, name, 18, false);
    }
    fs::write(&tests, format!("{initial}{regression}")).unwrap();
    fs::write(fixture.join("tests/measure.rs"), reviewed).unwrap();
    for (name, revision) in [
        ("pin", BASE),
        ("pin-first", FIRST),
        ("pin-literal", LITERAL),
        ("repair", REPAIR),
    ] {
        let code = snapshot(&trial.0, revision);
        let fails = matches!(revision, FIRST | LITERAL);
        fs::write(&source, &code).unwrap();
        measure(&model, name, if fails { 18 } else { 19 }, fails);
        fs::write(fixture.join("src/measure.rs"), code).unwrap();
        measure(
            &fixture,
            &format!("fixture-{name}"),
            if fails { 9 } else { 11 },
            fails,
        );
    }
    fs::write(source, original).unwrap();
    fs::write(tests, initial).unwrap();
    verify_full_snapshot(&full);
}

use super::publication::{guard, record, selection, LEDGER, VERDICT};
use crate::step_support::Repo;
use serde_json::Value;

pub(super) fn install(root: &Path) -> PathBuf {
    if let Some(path) = std::env::var_os("SG56_PACKAGE") {
        let dir = PathBuf::from(path);
        super::check_package(&dir, Path::new(env!("CARGO_BIN_EXE_lesscode-core"))).unwrap();
        return dir.join("lesscode-core");
    }
    let package = root.join("installed/bin");
    fs::create_dir_all(&package).unwrap();
    let cli = Path::new(env!("CARGO_BIN_EXE_lesscode-core"));
    let binary = package.join("lesscode-core");
    fs::copy(cli, &binary).unwrap();
    super::check_package(&package, cli).unwrap();
    println!("installed {}", binary.display());
    binary
}

#[test]
#[ignore = "requires offline project builds and pinned SG56_Z3"]
fn first_fault() {
    // Separate starting selection. A refused attempt requires a protected
    // retry, and must never become the literal fault's initial plan.
    let trial = effects::project();
    let fault = snapshot(&trial.0, FIRST);
    let repo = super::preflight::planned(&trial.0);
    repo.commit(&[("src/measure.rs", &fault)], "first fault");
    let v = super::preflight::check(&repo, 1, "pending");
    fs::copy(repo.dir.join(VERDICT), output().join("first.json")).unwrap();
    let checks = v["checks"].as_array().unwrap();
    assert!(
        checks
            .iter()
            .any(|c| c["name"] == "planted faults" && c["result"] == "refused"),
        "{checks:?}"
    );
    assert!(v["reasons"].to_string().contains("swap:<=-><"));
    assert_eq!(v["comparison"]["differences"], 7);
    assert!(v["comparison"]["concrete_replay"].as_array().unwrap().len() == 2);
    println!("first fault {}", v["reasons"]);
}

pub(super) fn literal(repo: &Repo, cmp: &Value, run: &Path) {
    let witness = &cmp["witness"];
    assert_eq!(
        witness["difference"]["case"]["Counts"],
        serde_json::json!([1, 0, 0, 1, 1])
    );
    assert_eq!(witness["replay"][0]["output"][2], 0);
    assert_eq!(witness["replay"][1]["output"][2], 3);
    fs::copy(repo.dir.join(VERDICT), output().join("literal.json")).unwrap();
    super::run(
        Command::new("tar")
            .arg("-czf")
            .arg(output().join("fault.tar.gz"))
            .current_dir(run)
            .args([
                "exchange",
                "equivalent.json",
                "planted.json",
                "step-run.json",
                "base-run.json",
            ]),
    )
    .unwrap();
}

pub(super) fn publish(repo: &Repo, label: &str, verdict: &Value) {
    let ledger = repo.dir.join(LEDGER);
    assert!(!ledger.try_exists().unwrap());
    assert_eq!(repo.git(&["rev-parse", "HEAD"]), verdict["revision"]);
    let selected = repo.json(&selection(repo));
    assert_eq!(selected["run"], verdict["comparison"]["run"]);
    assert_eq!(selected["status"], "complete");
    // Save the exact state before the first append for independent publication probes.
    super::run(
        Command::new("tar")
            .arg("-czf")
            .arg(output().join(format!("{label}.tar.gz")))
            .current_dir(&repo.dir)
            .arg("."),
    )
    .unwrap();
    record(repo, 0);
    let line = fs::read(&ledger).unwrap();
    assert_eq!(
        serde_json::from_slice::<Value>(&line).unwrap()["run"],
        selected["run"]
    );
    record(repo, 0);
    assert_eq!(fs::read(&ledger).unwrap(), line);
    let child = repo.commit(&[], label);
    guard(repo, &child, 0);
    println!("guard {label} {child} {}", selected["run"]);
    fs::write(output().join(format!("{label}.jsonl")), line).unwrap();
    repo.git(&["branch", label, &child]);
    repo.git(&["reset", "--hard", verdict["revision"].as_str().unwrap()]);
    assert!(repo.git(&["status", "--porcelain"]).is_empty());
}
