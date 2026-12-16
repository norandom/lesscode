//! Exercise the real reviewed plan with the offline toolchain and local solver.
use crate::step_support::Repo;
use lesscode_core::adapters::rust::threshold::effects::{OBSERVATIONS, VERSION};
use serde_json::{json, Value};
use std::fs;
use std::path::Path;

pub(super) fn declare(repo: &Repo, reviewed: &Path) {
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

pub(super) fn run_plan(repo: &Repo, solver: Option<&str>, code: i32, expected: &Value) -> Vec<u8> {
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
        binary: env!("CARGO_BIN_EXE_lesscode-core").into(),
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
pub(super) fn planned(root: &Path) -> Repo {
    let checkout = root.join("checkout");
    fs::create_dir(&checkout).unwrap();
    let dir = checkout.join("repo");
    fs::rename(root.join("repo"), &dir).unwrap();
    let repo = Repo {
        binary: super::installed::install(root),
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
pub(super) fn check(repo: &Repo, result: i32, status: &str) -> Value {
    let (rc, out, err) = repo.step("check", "share", &[]);
    eprintln!("{out}");
    assert_eq!(rc, Some(result), "{out} {err}");
    let v = repo.json(&repo.dir.join(".kiro/specs/share/verdict.json"));
    assert_eq!(v["comparison"]["status"], status, "{out} {err}");
    assert_eq!(
        v["comparison"]["publication"],
        if result == 0 { "verified" } else { "pending" }
    );
    v
}

#[cfg(target_arch = "x86_64")]
#[test]
#[ignore = "requires offline project builds and pinned SG56_Z3"]
fn reviewed_check_refuses_an_ordinary_green_literal_fault() {
    reviewed_literal(false);
}

#[cfg(target_arch = "x86_64")]
#[test]
#[ignore = "requires installed SG56_PACKAGE, SG56_Z3 and fresh SG56_OUT"]
fn installed_literal_and_two_repairs() {
    assert!(std::env::var_os("SG56_PACKAGE").is_some());
    assert!(super::installed::output().is_dir());
    reviewed_literal(true);
}

#[cfg(target_arch = "x86_64")]
fn reviewed_literal(publish: bool) {
    let trial = super::effects::project();
    let original = super::snapshot(&trial.0, super::BASE);
    let repair = super::snapshot(&trial.0, super::REPAIR);
    let fault = super::snapshot(&trial.0, super::LITERAL);
    let mut repo = planned(&trial.0);
    repo.commit(&[("src/measure.rs", &fault)], "literal");
    let v = check(&repo, 1, "sat");
    let checks = v["checks"].as_array().unwrap();
    assert!(checks[..7].iter().all(|c| c["result"] == "pass"));
    assert_eq!(checks[7]["name"], "solver");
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

    let handoff = &cmp["handoff"];
    assert_eq!(handoff["witnesses"][0]["solver"], cmp["witness"]);
    assert_eq!(handoff["witnesses"][0]["first"], cmp["first"]);
    assert_eq!(handoff["decision"]["action"], "repair");
    eprintln!("handoff {handoff}");
    if publish {
        super::installed::literal(&repo, cmp, &run);
    }
    let fixed = protect_and_repair(&mut repo, cmp, &original, &repair);
    if publish {
        publish_twice(&repo, &fixed);
    }
}

#[cfg(target_arch = "x86_64")]
fn protect_and_repair(repo: &mut Repo, cmp: &Value, original: &str, repair: &str) -> Value {
    let pin = repo.git(&["show", &format!("{}:tests/measure.rs", super::PIN)]) + "\n";
    fs::remove_file(repo.dir.join(".kiro/specs/share/verdict.json")).unwrap();
    repo.commit(&[("src/measure.rs", original)], "restore");
    let commit = repo.commit(&[("tests/measure.rs", &pin)], "pin");
    repo.work = repo.work.with_file_name("protected");
    let out = repo.work.with_extension("json");
    let (rc, stdout, err) = repo.step(
        "plan",
        "share",
        &[
            "--out",
            out.to_str().unwrap(),
            "--solver-path",
            &std::env::var("SG56_Z3").unwrap(),
            "--protect-refusal",
            cmp["run"].as_str().unwrap(),
        ],
    );
    assert_eq!(rc, Some(0), "{stdout} {err}");
    let plan = repo.json(&out);
    let protection = &plan["obligation"]["protection"];
    assert_eq!(protection["identity"]["pin"], commit);
    let case = &cmp["witness"]["difference"]["case"];
    let input = case.get("Counts").unwrap_or(&case["Script"]["word"]);
    assert_eq!(protection["replay"]["input"], *input);
    assert_eq!(plan["obligation"]["domain"]["cases"], 4109);
    let proof = repo.json(&repo.work.join("share/pin.json"));
    assert_eq!(proof["control"]["exit"], 100);
    eprintln!("pin control {}", proof["control"]);
    repo.commit(&[("src/measure.rs", repair)], "repair");
    qualify_repair(repo, cmp, protection)
}

#[cfg(target_arch = "x86_64")]
fn qualify_repair(repo: &Repo, cmp: &Value, protection: &Value) -> Value {
    let fixed = check(repo, 0, "bounded_unsat");
    verify_protected_runs(repo, &fixed["comparison"]);
    let retry = &fixed["comparison"]["handoff"];
    eprintln!("repair {retry}");
    assert_eq!(retry["prior_refusal"], cmp["run"]);
    assert_eq!(retry["witnesses"], cmp["handoff"]["witnesses"]);
    assert_eq!(retry["protection"], *protection);
    assert_ne!(retry["original_tests"], retry["candidate_tests"]);
    assert_eq!(retry["original_tests"], cmp["handoff"]["original_tests"]);
    assert_eq!(retry["cost"]["scope"]["tokens"]["delta"], -22);
    assert_eq!(retry["cost"]["scope"]["nodes"]["delta"], -17);
    assert_eq!(retry["cost"]["target"]["tokens"]["delta"], -42);
    assert_eq!(retry["pending"], json!([]));
    verify_bundle(repo, &fixed);
    fixed
}

#[cfg(target_arch = "x86_64")]
fn publish_twice(repo: &Repo, fixed: &Value) {
    super::installed::publish(repo, "repair", fixed);
    let repeat = check(repo, 0, "bounded_unsat");
    assert_eq!(repeat["revision"], fixed["revision"]);
    assert_ne!(repeat["comparison"]["run"], fixed["comparison"]["run"]);
    verify_protected_runs(repo, &repeat["comparison"]);
    verify_bundle(repo, &repeat);
    super::installed::publish(repo, "repeat", &repeat);
}

#[cfg(target_arch = "x86_64")]
fn verify_protected_runs(repo: &Repo, comparison: &Value) {
    let work = repo.work.join("share");
    let run = work
        .join("attempts")
        .join(comparison["run"].as_str().unwrap());
    let original = repo.json(&run.join("base-run.json"));
    let protected = repo.json(&work.join("faults/plan-run.json"));
    let edited = repo.json(&run.join("step-run.json"));
    for result in [&original, &protected, &edited] {
        assert_eq!(result["incomplete"], false);
        assert_eq!(result["workers"][0]["closing_baseline_passed"], true);
        eprintln!(
            "test files {} mutations {}",
            result["test_files_sha256"], result["counts_by_class"]
        );
    }
    verify_frozen_sources(repo, &original, &protected);
    assert_ne!(
        original["test_files_sha256"],
        protected["test_files_sha256"]
    );
    assert_eq!(edited["test_files_sha256"], protected["test_files_sha256"]);
    assert_eq!(comparison["domain"]["cases"], 4109);
    assert_eq!(comparison["differences"], 0);
    assert_eq!(comparison["controls"], "passed");
}

#[cfg(target_arch = "x86_64")]
fn verify_frozen_sources(repo: &Repo, original: &Value, protected: &Value) {
    // Mutation runs list only the chosen functions and their callers.
    // Compare the entire source closure in the two frozen baselines.
    let first = repo.json(
        &repo
            .work
            .with_file_name("unprotected")
            .join("share/baseline.json"),
    );
    let retry = repo.json(&repo.work.join("share/baseline.json"));
    let scope = retry["run"]["files"].as_array().unwrap();
    assert_eq!(scope.len(), 8);
    assert_eq!(first["run"]["files"], retry["run"]["files"]);
    for path in scope {
        let path = path.as_str().unwrap();
        assert!(first["inputs"][path]["sha256"].is_string());
        assert_eq!(first["inputs"][path], retry["inputs"][path]);
    }
    for receipt in [original, protected] {
        let sources = receipt["source_files_sha256"].as_object().unwrap();
        assert!(sources.contains_key("src/measure.rs"));
        for (path, hash) in sources {
            assert_eq!(hash, &retry["inputs"][path]["sha256"]);
        }
    }
}

#[cfg(target_arch = "x86_64")]
fn verify_bundle(repo: &Repo, v: &Value) {
    use lesscode_core::specimen_runner::sha256_hex_bytes;
    let cmp = &v["comparison"];
    let root = repo
        .dir
        .join(".kiro/specs/share/evidence.json.d")
        .join(cmp["run"].as_str().unwrap());
    let path = root.join("manifest.json");
    let manifest = repo.json(&path);
    assert_eq!(manifest["schema"], "step-manifest-v1");
    assert_eq!(manifest["run"], cmp["run"]);
    assert_eq!(manifest["candidate"], v["revision"]);
    assert_eq!(manifest["receipts"].as_array().unwrap().len(), 24);
    assert_eq!(
        cmp["manifest_sha256"],
        sha256_hex_bytes(&fs::read(path).unwrap())
    );
    let mut paths = std::collections::BTreeSet::new();
    for item in manifest["artifacts"].as_array().unwrap() {
        let name = item["path"].as_str().unwrap();
        assert!(paths.insert(name));
        let bytes = fs::read(root.join(name)).unwrap();
        assert_eq!(item["bytes"], bytes.len());
        assert_eq!(item["sha256"], sha256_hex_bytes(&bytes));
    }
    assert_eq!(paths.len(), 18);
    assert!(paths.contains("pin.json"));
    assert!(paths.contains("exchange/difference.smt2"));
    assert!(!paths.contains("verdict.json"));
    eprintln!("sealed {root:?}");
    if let Some(out) = std::env::var_os("SG56_CAPTURE") {
        assert!(!Path::new(&out).exists());
        super::run(
            std::process::Command::new("cp")
                .arg("-R")
                .arg(&repo.dir)
                .arg(out),
        )
        .unwrap();
    }
}
