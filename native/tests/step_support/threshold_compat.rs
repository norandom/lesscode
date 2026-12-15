//! Exercise ordinary entry points in the same Python-free project environment.
use super::installed::{install, output};
use super::publication::{guard, record, LEDGER, SPEC, VERDICT};
use super::{effects, run, Trial};
use crate::step_support::{toy, Repo, APP};
use serde_json::{json, Value};
use std::fs;
use std::path::Path;
use std::process::Command;

fn legacy_plan(repo: &Repo, root: &Path) {
    let path = root.join("config.json");
    let config = json!({"language":"python","source_root":repo.dir,"files":["src/app.py"],
        "test":[toy(),"--file","src/app.py","--print","TOY RAN","--expect","if a > 3:"],
        "timeout_floor_s":10, "timeout_ceiling_s":60});
    fs::write(&path, config.to_string()).unwrap();
    let out = output().join("legacy-plan.json");
    run(Command::new(&repo.binary)
        .args(["step", "plan", "--config"])
        .arg(path)
        .arg("--work")
        .arg(root.join("plan"))
        .arg("--out")
        .arg(&out))
    .unwrap();
    let plan = repo.json(&out);
    assert_eq!(plan["receipt"], "step-plan-v1");
    assert_eq!(plan["incomplete"], false);
    assert!(plan["obligation"].is_null());
    assert!(!plan["functions"].as_array().unwrap().is_empty());
}

#[test]
#[ignore = "installed compatibility lane"]
fn legacy_workflow() {
    let trial = Trial::new();
    let mut repo = Repo::new("sg56-history");
    repo.binary = install(&trial.0);
    legacy_plan(&repo, &trial.0);
    let history = include_str!("../fixtures/sg56/ledger.jsonl");
    repo.commit(&[(LEDGER, history)], "historical ledger");
    repo.begin("share", json!({}));
    repo.commit(
        &[("tests/expect.txt", "if a > 3:\nstate.total = a\n")],
        "pin",
    );
    let change = APP.replace("raise ValueError(\"big\")", "raise ValueError");
    repo.commit(&[("src/app.py", &change)], "simplify");
    let (rc, stdout, err) = repo.step("check", "share", &[]);
    assert_eq!(rc, Some(0), "{stdout} {err}");
    let v = repo.json(&repo.dir.join(VERDICT));
    assert!(v["comparison"].is_null());
    assert!(v["checks"]
        .as_array()
        .unwrap()
        .iter()
        .any(|c| c["name"] == "planted faults" && c["result"] == "pass"));
    record(&repo, 0);
    let ledger = fs::read_to_string(repo.dir.join(LEDGER)).unwrap();
    let row: Value = serde_json::from_str(ledger.strip_prefix(history).unwrap()).unwrap();
    assert_eq!(row["result"], "accepted");
    assert!(row.get("solver").is_none());
    fs::write(output().join("legacy.jsonl"), ledger).unwrap();
    let child = repo.commit(&[], "record");
    guard(&repo, &child, 0);
    repo.git(&["branch", "unrelated", "main"]);
    let (rc, msg) = repo.cli(&["guard", "--branch", "unrelated"], "");
    assert_eq!(rc, Some(0), "{msg}");
    assert!(msg.contains("not a step branch"));
    repo.commit(&[("tests/expect.txt", "if a > 3:\n")], "change a pin");
    assert_eq!(
        repo.cli(
            &[
                "record",
                "--declaration",
                SPEC,
                "--override",
                "--reason",
                "documented exception"
            ],
            ""
        )
        .0,
        Some(0)
    );
    repo.commit(&[], "exception");
    let (rc, msg) = repo.cli(&["guard", "--branch", "step/share"], "");
    assert_eq!(rc, Some(0), "{msg}");
    assert!(msg.contains("overridden (documented exception)"));
}

#[test]
#[ignore = "requires pinned SG56_Z3 and the offline toolchain"]
fn missing_tools_are_independent() {
    let trial = effects::project();
    let root = &trial.0;
    let review = root.join("reviewed/a");
    let checkout = root.join("checkout");
    fs::create_dir(&checkout).unwrap();
    fs::rename(root.join("repo"), checkout.join("repo")).unwrap();
    let mut repo = Repo {
        binary: install(root),
        dir: checkout.join("repo"),
        work: root.join("missing-project"),
    };
    super::preflight::declare(&repo, &review);
    let git = run(Command::new("which").arg("git")).unwrap();
    let bin = root.join("git-only");
    fs::create_dir(&bin).unwrap();
    std::os::unix::fs::symlink(git.trim(), bin.join("git")).unwrap();
    let work = repo.work.join("share");
    let result = Command::new(&repo.binary)
        .env("PATH", &bin)
        .args(["step", "plan", "--declaration", SPEC, "--repo"])
        .arg(&repo.dir)
        .arg("--work")
        .arg(&work)
        .arg("--out")
        .arg(output().join("missing-project.json"))
        .arg("--solver-path")
        .arg(std::env::var_os("SG56_Z3").unwrap())
        .output()
        .unwrap();
    let message = String::from_utf8_lossy(&result.stderr);
    println!("project tool missing {message}");
    assert_eq!(result.status.code(), Some(3), "{message}");
    assert!(message.contains("cargo: No such file"), "{message}");
    fs::write(output().join("missing-project.log"), &result.stderr).unwrap();
    let required = fs::read(work.join("obligation.json")).unwrap();
    assert!(work.join("solver/solver-version.command.json").is_file());
    repo.work = root.join("missing-solver");
    let expected = repo.json(&review.join("unprotected-plan.json"));
    assert_eq!(
        super::preflight::run_plan(&repo, None, 2, &expected),
        required
    );
    let plan = repo.json(&repo.work.with_extension("json"));
    assert_eq!(plan["preflight"]["reason"], "no --solver-path supplied");
    fs::copy(
        repo.work.with_extension("json"),
        output().join("missing-solver.json"),
    )
    .unwrap();
}

fn bounded(report: &Value) -> bool {
    *report
        == json!({
            "target":"x86_64-unknown-linux-gnu","language":"rust","observer":"trial-counts-v1",
            "cases":4109,"method":"enumeration","mutation_credit":false,"search_credit":false,
            "mixed_language":false,"libafl":false,"release":false
        })
}

#[test]
#[ignore = "read both installed publications"]
fn qualification_scope() {
    for name in ["repair", "repeat"] {
        let trial = Trial::new();
        super::matrix::unpack(name, &trial.0);
        let read =
            |file: &Path| -> Value { serde_json::from_slice(&fs::read(file).unwrap()).unwrap() };
        let v = read(&trial.0.join(VERDICT));
        let comparison = &v["comparison"];
        assert_eq!(comparison["status"], "bounded_unsat");
        assert_eq!(comparison["domain"]["cases"], 4109);
        let root = trial
            .0
            .join(".kiro/specs/share/evidence.json.d")
            .join(comparison["run"].as_str().unwrap());
        let plan = read(&root.join("obligation.json"));
        let pairs = plan["pairs"].as_array().unwrap();
        assert_eq!(pairs.len(), 8);
        assert!(pairs.iter().all(|p| p["language"] == "rust"
            && p["crossing"] == false
            && p["coverage"] == "covered"));
        let calibration = read(&root.join("exchange/calibration.json"));
        let data = &calibration["enumeration"];
        for side in ["original", "repeat", "candidate"] {
            let version = data[side]["identity"]["rustc"].as_str().unwrap();
            assert!(version
                .lines()
                .any(|l| l == "host: x86_64-unknown-linux-gnu"));
            assert_eq!(data[side]["records"].as_array().unwrap().len(), 4109);
        }
        let host = data["candidate"]["identity"]["rustc"]
            .as_str()
            .unwrap()
            .lines()
            .find_map(|l| l.strip_prefix("host: "))
            .unwrap();
        let report = json!({"target":host,
            "language":pairs[0]["language"],"mixed_language":pairs[0]["crossing"],
            "observer":plan["effects"]["observer"],"cases":data["cases"].as_array().unwrap().len(),
            "method":data["method"],"mutation_credit":data["mutation_credit"],"search_credit":data["search_credit"],
            "libafl":false,"release":false});
        assert!(bounded(&report));
        for key in [
            "mutation_credit",
            "search_credit",
            "mixed_language",
            "libafl",
            "release",
        ] {
            let mut overclaim = report.clone();
            overclaim[key] = json!(true);
            assert!(!bounded(&overclaim));
        }
        fs::write(
            output().join(format!("{name}-scope.json")),
            report.to_string(),
        )
        .unwrap();
    }
}
