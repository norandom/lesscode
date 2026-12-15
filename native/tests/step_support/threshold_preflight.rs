//! Exercise the real reviewed plan with the offline toolchain and local solver.
use crate::step_support::Repo;
use lesscode_core::adapters::rust::threshold::effects::{OBSERVATIONS, VERSION};
use serde_json::{json, Value};
use std::fs;
use std::path::Path;

fn declare(repo: &Repo, reviewed: &Path) {
    let scope = repo.json(&reviewed.join("scope.json"));
    let pairs: Vec<_> = scope["files"]
        .as_array()
        .unwrap()
        .iter()
        .map(|file| {
            json!({
                "component":"trial","location":file,"language":"rust","crossing":false,
                "observations":OBSERVATIONS
            })
        })
        .collect();
    let policy = json!([{
        "schema":1,"branch":"step/share","step":"share","observer":VERSION,
        "sources":["src"],"tests":scope["test_paths"],"build_inputs":["Cargo.toml","Cargo.lock"],
        "observer_source":"src/main.rs","projection":"review/project.rs","pairs":pairs,
        "tools":{"rustc":"1.98.1","cargo-nextest":"0.9.143"}
    }]);
    repo.git(&["checkout", "-q", "-b", "main"]);
    repo.commit(&[(".kiro/observers.json", &policy.to_string())], "review");
    repo.begin(
        "share",
        json!({
            "observer":VERSION,"language":"rust","scope":scope["files"],"focus":scope["functions"],
            "test":scope["test"],"test_paths":scope["test_paths"],
            "run":{"workers":1,"invalid_output_patterns":scope["invalid_output_patterns"],
                "runner_evidence_patterns":scope["runner_evidence_patterns"],
                "timeout_floor_s":60,"timeout_ceiling_s":240}
        }),
    );
}

fn run_plan(repo: &Repo, solver: Option<&str>, code: i32, expected: &Value) -> Vec<u8> {
    let out = repo.work.with_extension("json");
    let mut args = vec!["--out", out.to_str().unwrap()];
    if let Some(path) = solver {
        args.extend(["--solver-path", path]);
    }
    let (rc, stdout, stderr) = repo.step("plan", "share", &args);
    assert_eq!(rc, Some(code), "{stdout}\n{stderr}");
    let result = repo.json(&out);
    assert_eq!(result["functions"], expected["functions"]);
    assert_eq!(result["incomplete"], code != 0);
    if code == 0 {
        assert_eq!(result["preflight"]["status"], "verified");
    } else {
        assert_eq!(result["preflight"]["status"], "blocked");
        assert!(
            stderr.contains("step plan") && stderr.contains("--solver-path"),
            "{stderr}"
        );
    }
    let bytes = fs::read(repo.work.join("share/obligation.json")).unwrap();
    let obligation: Value = serde_json::from_slice(&bytes).unwrap();
    assert_eq!(result["obligation"], obligation);
    assert_eq!(obligation["required"], true);
    assert_eq!(obligation["domain"]["cases"], 4109);
    let pairs = obligation["pairs"].as_array().unwrap();
    assert_eq!(pairs.len(), 8);
    assert!(
        pairs.iter().all(|p| p["coverage"] == "covered"),
        "{pairs:?}"
    );
    bytes
}

#[test]
#[ignore = "requires the offline SG56 project toolchain and pinned SG56_Z3"]
fn same_required_plan_with_verified_absent_and_substituted_solver() {
    let trial = super::effects::project();
    let root = &trial.0;
    let reviewed = root.join("reviewed/a");
    // Repo owns its parent directory. Leave the archive and other runs to Trial.
    let checkout = root.join("checkout");
    fs::create_dir(&checkout).unwrap();
    let dir = checkout.join("repo");
    fs::rename(root.join("repo"), &dir).unwrap();
    let mut repo = Repo {
        dir,
        work: root.join("valid"),
    };
    declare(&repo, &reviewed);
    let before = repo.state();
    let expected = repo.json(&reviewed.join("unprotected-plan.json"));
    let solver = std::env::var("SG56_Z3").unwrap();
    let valid = run_plan(&repo, Some(&solver), 0, &expected);
    repo.work = root.join("absent");
    assert_eq!(run_plan(&repo, None, 2, &expected), valid);
    repo.work = root.join("substituted");
    assert_eq!(run_plan(&repo, Some("/bin/true"), 2, &expected), valid);
    assert_eq!(repo.state(), before);
}

#[cfg(target_arch = "x86_64")]
fn planned(root: &Path) -> Repo {
    let checkout = root.join("checkout");
    fs::create_dir(&checkout).unwrap();
    let dir = checkout.join("repo");
    fs::rename(root.join("repo"), &dir).unwrap();
    let repo = Repo {
        dir,
        work: root.join("unprotected"),
    };
    let reviewed = root.join("reviewed/a");
    declare(&repo, &reviewed);
    let expected = repo.json(&reviewed.join("unprotected-plan.json"));
    let solver = std::env::var("SG56_Z3").unwrap();
    run_plan(&repo, Some(&solver), 0, &expected);
    repo
}

#[cfg(target_arch = "x86_64")]
fn check(repo: &Repo, result: i32, status: &str) -> Value {
    let (rc, out, err) = repo.step("check", "share", &[]);
    eprintln!("{out}");
    assert_eq!(rc, Some(result), "{out} {err}");
    let v = repo.json(&repo.dir.join(".kiro/specs/share/verdict.json"));
    assert_eq!(v["comparison"]["status"], status, "{out} {err}");
    assert_eq!(v["comparison"]["publication"], "pending");
    v
}

#[cfg(target_arch = "x86_64")]
#[test]
#[ignore = "requires offline project builds and pinned SG56_Z3"]
fn reviewed_check_refuses_an_ordinary_green_literal_fault() {
    let trial = super::effects::project();
    let fault = super::snapshot(&trial.0, super::LITERAL);
    let repo = planned(&trial.0);
    repo.commit(&[("src/measure.rs", &fault)], "literal");
    let v = check(&repo, 1, "sat");
    let checks = v["checks"].as_array().unwrap();
    assert!(checks[..7].iter().all(|c| c["result"] == "pass"));
    assert_eq!(checks[7]["result"], "refused");
    let cmp = &v["comparison"];
    assert_eq!(cmp["differences"], 10);
    assert_eq!(cmp["controls"], "passed");
    let run = repo
        .work
        .join("share/attempts")
        .join(cmp["run"].as_str().unwrap());
    let saved = repo.json(&run.join("exchange/solution.json"));
    assert_eq!(saved["outcome"]["witness"], cmp["witness"]);
    assert_eq!(saved["outcome"]["first"], cmp["first_replay"]);
    for path in [
        "base-run.json",
        "step-run.json",
        "equivalent.json",
        "planted.json",
    ] {
        assert!(run.join(path).is_file());
    }
}
