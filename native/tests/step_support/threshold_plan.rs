//! Exercise the actual CLI with separate base, step, working copy and work directory.
use super::step_support::Repo;
use serde_json::{json, Value};
use std::fs;
use std::process::Command;

const POLICY: &str = ".kiro/observers.json";
const CODE: &str = "pub fn above(n: u64) -> bool { n > 3 }\n";

fn project(name: &str) -> Repo {
    let repo = Repo::new(name);
    let policy = json!([{
        "schema":1,"branch":"step/share","step":"share","observer":"counts-v1",
        "sources":["src"],"tests":["tests/"],"build_inputs":["Cargo.toml","Cargo.lock"],
        "observer_source":"src/main.rs","projection":"review/project.rs",
        "pairs":[
          {"component":"threshold","location":"src/lib.rs","language":"rust","crossing":false,"observations":["exit"]},
          {"component":"other","location":"src/app.py","language":"python","crossing":false,"observations":["text"]},
          {"component":"bridge","location":"src/main.rs","language":"rust","crossing":true,"observations":["calls"]}
        ],
        "tools":{"rustc":"1.98.1","cargo-nextest":"0.9.143"}
    }]);
    repo.commit(
        &[
            (POLICY, &policy.to_string()),
            ("src/lib.rs", CODE),
            ("src/helper.rs", "// helper"),
            ("src/main.rs", "fn main() {}"),
            ("review/project.rs", "// projection"),
            ("Cargo.toml", "[package]"),
            ("Cargo.lock", "version = 4"),
            ("notes", "old"),
        ],
        "review",
    );
    repo.begin("share", json!({
        "language":"rust","scope":["src/lib.rs"],"focus":{},
        "observer":"counts-v1", "test":["sh","-ec","test -f src/helper.rs && test ! -f notes && touch ran"]
    }));
    repo
}

fn plan(repo: &Repo, extra: &[&str]) -> (i32, String) {
    let output = Command::new(env!("CARGO_BIN_EXE_lesscode-core"))
        .args([
            "step",
            "plan",
            "--declaration",
            &Repo::declaration_path("share"),
            "--repo",
        ])
        .arg(&repo.dir)
        .arg("--work")
        .arg(&repo.work)
        .arg("--out")
        .arg(repo.work.with_extension("json"))
        .args(extra)
        .output()
        .unwrap();
    (
        output.status.code().unwrap(),
        String::from_utf8_lossy(&output.stderr).into_owned(),
    )
}

fn read(repo: &Repo, path: &str) -> Value {
    serde_json::from_slice(&fs::read(repo.work.join(path)).unwrap()).unwrap()
}

#[test]
fn freezes_reviewed_inputs_before_isolated_mutation() {
    let repo = project("frozen");
    repo.write("notes", "unrelated");
    let (code, stderr) = plan(&repo, &[]);
    assert_eq!(code, 2, "{stderr}");
    let baseline = read(&repo, "baseline.json");
    assert_eq!(baseline["base"], repo.git(&["rev-parse", "main"]));
    assert_eq!(baseline["review"]["observer"], "counts-v1");
    assert_eq!(baseline["run"]["workers"], 2);
    for file in [
        "src/helper.rs",
        "src/main.rs",
        "review/project.rs",
        "tests/expect.txt",
        "Cargo.lock",
    ] {
        assert_eq!(
            baseline["inputs"][file]["sha256"].as_str().unwrap().len(),
            64
        );
    }
    assert!(!repo.dir.join("ran").exists());
    assert_eq!(
        fs::read_to_string(repo.dir.join("notes")).unwrap(),
        "unrelated"
    );
}

#[test]
fn dirty_inputs_and_uncommitted_additions_block_planning() {
    let repo = project("dirty-review");
    for file in [
        "src/helper.rs",
        "src/main.rs",
        "review/project.rs",
        "Cargo.toml",
        "Cargo.lock",
        POLICY,
        "tests/new.rs",
    ] {
        let path = repo.dir.join(file);
        let old = fs::read(&path).ok();
        repo.write(file, "changed");
        let (code, message) = plan(&repo, &[]);
        assert_eq!(code, 3, "{file}: {message}");
        assert!(message.contains(file), "{message}");
        match old {
            Some(data) => fs::write(path, data).unwrap(),
            None => fs::remove_file(path).unwrap(),
        }
    }
    fs::remove_file(repo.dir.join("tests/expect.txt")).unwrap();
    assert!(plan(&repo, &[]).1.contains("tests/expect.txt"));
    assert!(!repo.work.exists());
}

#[test]
fn committed_changes_cannot_redefine_the_review_or_the_branch() {
    let repo = project("committed-review");
    let declaration = Repo::declaration_path("share");
    let original = fs::read_to_string(repo.dir.join(&declaration)).unwrap();
    let mut omitted: Value = serde_json::from_str(&original).unwrap();
    omitted.as_object_mut().unwrap().remove("observer");
    repo.commit(&[(&declaration, &omitted.to_string())], "omit");
    assert!(plan(&repo, &[]).1.contains("counts-v1"));
    repo.commit(
        &[(&declaration, &original), ("src/helper.rs", "changed")],
        "change",
    );
    assert!(plan(&repo, &[]).1.contains("src/helper.rs"));
    repo.commit(
        &[("src/helper.rs", "// helper"), ("tests/extra.rs", "new")],
        "add",
    );
    assert!(plan(&repo, &[]).1.contains("tests/extra.rs"));
    repo.commit(
        &[(&Repo::declaration_path("other"), &original)],
        "ambiguous",
    );
    assert!(plan(&repo, &[]).1.contains("ambiguous"));
    assert!(!repo.work.exists());
}

#[test]
fn baseline_policy_cannot_be_substituted_on_the_step() {
    let repo = project("policy");
    let path = Repo::declaration_path("share");
    let replace = |file: &str| {
        fs::read_to_string(repo.dir.join(file))
            .unwrap()
            .replace("counts-v1", "other-v1")
    };
    repo.commit(
        &[(POLICY, &replace(POLICY)), (&path, &replace(&path))],
        "substitute",
    );
    assert!(plan(&repo, &[]).1.contains("counts-v1"));
    assert!(!repo.work.exists());
}

#[test]
fn rejects_a_changed_mode_or_link_before_executing() {
    use std::os::unix::fs::{symlink, PermissionsExt};
    let repo = project("input-mode");
    let helper = repo.dir.join("src/helper.rs");
    fs::set_permissions(&helper, fs::Permissions::from_mode(0o755)).unwrap();
    assert!(plan(&repo, &[]).1.contains("src/helper.rs"));
    fs::remove_file(&helper).unwrap();
    symlink("lib.rs", &helper).unwrap();
    assert!(plan(&repo, &[]).1.contains("src/helper.rs"));
    assert!(!repo.work.exists());
}

#[test]
fn required_plan_keeps_each_gap_and_the_ordinary_results() {
    let repo = project("obligation");
    let (code, message) = plan(&repo, &[]);
    assert_eq!(code, 2, "{message}");
    assert!(message.contains("required"));
    let obligation = read(&repo, "obligation.json");
    let result: Value =
        serde_json::from_slice(&fs::read(repo.work.with_extension("json")).unwrap()).unwrap();
    assert_eq!(result["obligation"], obligation);
    assert_eq!(result["incomplete"], true);
    assert!(!result["functions"].as_array().unwrap().is_empty());
    assert_eq!(obligation["required"], true);
    assert_eq!(obligation["solver"]["query_seconds"], 10);
    assert_eq!(obligation["domain"]["cases"], 4109);
    assert_eq!(
        obligation["baseline_sha256"],
        lesscode_core::specimen_runner::sha256_hex_bytes(
            &fs::read(repo.work.join("baseline.json")).unwrap()
        )
    );
    let pairs = &obligation["pairs"];
    assert_eq!(pairs[0]["coverage"], "partial");
    assert_eq!(pairs[1]["coverage"], "unsupported");
    assert_eq!(pairs[2]["coverage"], "partial");
    assert_eq!(pairs[1]["location"], "src/app.py");
    assert_eq!(pairs[2]["observations"][0], "calls");
    assert!(pairs[2]["reason"].as_str().unwrap().contains("crossing"));
}

#[test]
fn blocked_preflight_preserves_ordinary_checks_and_prints_a_fresh_retry() {
    let repo = project("retry owner's path");
    let (code, message) = plan(&repo, &["--solver-path", "relative"]);
    assert_eq!(code, 2, "{message}");
    let result: Value =
        serde_json::from_slice(&fs::read(repo.work.with_extension("json")).unwrap()).unwrap();
    assert_eq!(result["obligation"], read(&repo, "obligation.json"));
    assert!(!result["functions"].as_array().unwrap().is_empty());
    let check = &result["preflight"];
    assert_eq!(check["status"], "blocked");
    let reason = if cfg!(target_arch = "x86_64") {
        "supply an absolute UTF-8 path to Z3"
    } else {
        "the reviewed Z3 build requires Linux x64"
    };
    assert_eq!(check["reason"], reason);
    let retry = check["retry"].as_str().unwrap();
    for arg in [
        "step plan",
        "--repo",
        "--declaration",
        "--solver-path",
        "--work",
        "--out",
    ] {
        assert!(retry.contains(arg), "{retry}");
    }
    assert!(message.contains(retry), "{message}");
    let command = retry.replacen("lesscode-core", "\"$1\"", 1);
    let output = Command::new("sh")
        .args(["-c", &command, "retry", env!("CARGO_BIN_EXE_lesscode-core")])
        .output()
        .unwrap();
    assert_eq!(output.status.code(), Some(2), "{output:?}");
    assert_eq!(
        read(&repo, "retry-1/plan.json")["obligation"],
        result["obligation"]
    );
}

#[test]
fn plan_cannot_overwrite_solver_evidence() {
    let repo = project("overlap");
    let output = repo.work.join("share/solver/solver-version.command.json");
    let (rc, _, error) = repo.step("plan", "share", &["--out", output.to_str().unwrap()]);
    assert_eq!(rc, Some(3), "{error}");
    assert!(error.contains("overlaps"), "{error}");
    assert!(!output.exists());
}

#[test]
fn missing_project_tool_cannot_erase_the_obligation() {
    let repo = project("unavailable");
    let path = Repo::declaration_path("share");
    let mut d: Value = serde_json::from_slice(&fs::read(repo.dir.join(&path)).unwrap()).unwrap();
    d["test"] = json!(["absent-project-tool"]);
    repo.commit(&[(&path, &d.to_string())], "tool unavailable");
    assert_ne!(plan(&repo, &[]).0, 0);
    assert_eq!(read(&repo, "obligation.json")["required"], true);
}

#[test]
fn ordinary_success_cannot_discharge_a_reviewed_step() {
    let repo = project("unjudged");
    let path = Repo::declaration_path("share");
    let mut d: Value = serde_json::from_slice(&fs::read(repo.dir.join(&path)).unwrap()).unwrap();
    d["test"] = json!(["true"]);
    d["focus"] = json!({"src/lib.rs":["above"]});
    repo.commit(&[(&path, &d.to_string())], "ordinary success");
    let (code, stdout, stderr) = repo.step("check", "share", &[]);
    assert_eq!(code, Some(2), "{stdout} {stderr}");
    assert!(stdout.contains("required"), "{stdout}");
}

#[test]
fn reviewed_retries_replace_the_expectation_and_keep_refusal_lineage() {
    use lesscode_core::specimen_runner::sha256_hex_bytes;
    let repo = project("attempt");
    let key = sha256_hex_bytes(Repo::declaration_path("share").as_bytes());
    let state = repo.dir.join(".git/lesscode/attempts").join(key);
    let active = state.join("expected.json");
    let expected = || -> Value { serde_json::from_slice(&fs::read(&active).unwrap()).unwrap() };
    let plan = repo.work.join("share/obligation.json");
    fs::create_dir_all(plan.parent().unwrap()).unwrap();
    fs::write(&plan, b"{}").unwrap();
    let candidate = repo.commit(&[("notes", "outside scope")], "force ordinary refusal");
    let refuse = || {
        let (code, out, err) = repo.step("check", "share", &[]);
        assert_eq!(code, Some(1), "{out} {err}");
        assert!(active.is_file(), "missing durable expectation after check");
        expected()
    };
    let first = refuse();
    assert_eq!(first["step"], "share");
    assert_eq!(first["candidate"], candidate);
    assert_eq!(first["plan_sha256"], sha256_hex_bytes(b"{}"));
    assert_eq!(first["status"], "refused");
    assert!(first["prior_refusal"].is_null());
    assert!(first["reasons"].to_string().contains("outside the scope"));
    let repeated = refuse();
    assert_ne!(first["run"], repeated["run"]);
    assert_eq!(repeated["prior_refusal"], first["run"]);
    let saved = state.join(format!("{}.json", first["run"].as_str().unwrap()));
    assert_eq!(
        serde_json::from_slice::<Value>(&fs::read(saved).unwrap()).unwrap(),
        first
    );
    fs::write(&plan, b"{ }").unwrap();
    let repair = repo.commit(&[("notes", "still out of scope")], "try a repair");
    let next = refuse();
    assert_eq!(next["prior_refusal"], repeated["run"]);
    assert_eq!(next["candidate"], repair);
    assert_eq!(next["plan_sha256"], sha256_hex_bytes(b"{ }"));
    dirty_retry(&repo, &next, expected);
}

fn dirty_retry(repo: &Repo, next: &Value, expected: impl Fn() -> Value) {
    // The dirty input prevents even opening a Context in the next process.
    // Its predecessor must already be unusable, despite the old outputs.
    let verdict = repo.dir.join(".kiro/specs/share/verdict.json");
    let bytes = fs::read(&verdict).unwrap();
    repo.write("src/lib.rs", "// dirty");
    let (code, _, err) = repo.step("check", "share", &[]);
    assert_eq!(code, Some(3), "{err}");
    assert!(err.contains("differs from what is committed"), "{err}");
    let interrupted = expected();
    assert_eq!(interrupted["status"], "incomplete");
    assert_ne!(interrupted["run"], next["run"]);
    assert_eq!(interrupted["prior_refusal"], next["run"]);
    assert_eq!(fs::read(verdict).unwrap(), bytes);

    let (code, message) = repo.cli(
        &[
            "check",
            "--declaration",
            "./.kiro/specs/share/../share/step.json",
            "--work",
            repo.work.to_str().unwrap(),
        ],
        "",
    );
    assert_eq!(code, Some(3), "{message}");
    let alias = expected();
    assert_eq!(alias["status"], "incomplete");
    assert_ne!(alias["run"], interrupted["run"]);
}

#[test]
fn required_check_keeps_ordinary_refusal_and_blocks_stale_publication() {
    let repo = project("combined");
    repo.commit(&[("notes", "outside")], "ordinary refusal");
    let (rc, out, err) = repo.step("check", "share", &[]);
    assert_eq!(rc, Some(1), "{out} {err}");
    let path = ".kiro/specs/share/verdict.json";
    let mut verdict = repo.json(&repo.dir.join(path));
    assert_eq!(verdict["comparison"]["status"], "pending");
    assert!(verdict["reasons"].to_string().contains("outside the scope"));
    assert!(verdict["reasons"].to_string().contains("obligation.json"));
    #[cfg(not(target_arch = "x86_64"))]
    assert!(verdict["comparison"]["reason"]
        .as_str()
        .unwrap()
        .contains("reviewed trial checks require Linux x64"));
    verdict["result"] = json!("accepted");
    repo.write(path, &verdict.to_string());
    let (rc, message) = repo.cli(
        &["record", "--declaration", &Repo::declaration_path("share")],
        "",
    );
    assert_eq!(rc, Some(1), "{message}");
    assert!(!repo.dir.join(".kiro/steps/ledger.jsonl").exists());
}

#[test]
fn check_recomputes_frozen_inputs_and_obligation_even_after_refusal() {
    let repo = project("recompute");
    assert_eq!(plan(&repo, &[]).0, 2);
    repo.commit(&[("notes", "outside")], "force ordinary refusal");
    let check = |reason: &str| {
        let (rc, output) = repo.cli(
            &[
                "check",
                "--declaration",
                &Repo::declaration_path("share"),
                "--work",
                repo.work.to_str().unwrap(),
            ],
            "",
        );
        assert_eq!(rc, Some(1), "{output}");
        assert!(output.contains(reason), "{output}");
        #[cfg(not(target_arch = "x86_64"))]
        assert!(
            output.contains("reviewed trial checks require Linux x64"),
            "{output}"
        );
    };
    check("uncovered plan");
    let file = repo.work.join("obligation.json");
    let original = fs::read(&file).unwrap();
    fs::write(&file, b"{}").unwrap();
    check("differs from recomputed plan");
    fs::write(&file, original).unwrap();
    repo.write("review/project.rs", "dirty");
    check("stale source");
    repo.commit(
        &[("review/project.rs", "substitution")],
        "replace projection",
    );
    check("changed fixed input");
}

#[test]
fn refreshed_plan_needs_a_real_refusal_and_a_tests_only_pin() {
    let repo = project("invalid-refusal");
    repo.commit(&[("tests/check.rs", "added")], "new test");
    let (rc, error) = plan(&repo, &["--protect-refusal", &"f".repeat(64)]);
    assert_eq!(rc, 3, "{error}");
    assert!(error.contains("missing refusal"), "{error}");
    assert!(!repo.work.exists());
}

#[test]
fn an_agent_can_stop_without_erasing_the_refusal_or_skipping_pending_work() {
    let mut repo = project("retain");
    repo.commit(&[("notes", "outside scope")], "ordinary refusal");
    let reason = "Sharing the last decision would require another wrapper.";
    let (rc, out, err) = repo.step("check", "share", &["--retain-reason", reason]);
    assert_eq!(rc, Some(1), "{out} {err}");
    let v = repo.json(&repo.dir.join(".kiro/specs/share/verdict.json"));
    let h = &v["comparison"]["handoff"];
    assert_eq!(h["decision"], json!({"action":"retain","reason":reason}));
    assert_eq!(h["result"], "refused");
    assert_eq!(h["pending"], json!(["solver"]));
    repo.work = repo.work.with_file_name("new-plan");
    let id = h["run"].as_str().unwrap();
    let (rc, error) = plan(&repo, &["--protect-refusal", id]);
    assert_eq!(rc, 3);
    assert!(error.contains("tests-only"), "{error}");
}

#[test]
fn reviewed_outputs_must_be_disjoint_and_canonical_before_writing() {
    let repo = project("disjoint");
    let file = Repo::declaration_path("share");
    let mut d = repo.json(&repo.dir.join(&file));
    let ledger = d["outputs"]["ledger"].clone();
    for path in [
        "src/helper.rs",
        "review/project.rs",
        ".kiro/observers.json",
        "a/./b",
        "a//b",
        ledger.as_str().unwrap(),
    ] {
        d["outputs"]["verdict"] = json!(path);
        repo.commit(&[(&file, &d.to_string())], "invalid output");
        let (rc, _, err) = repo.step("check", "share", &[]);
        assert_eq!(rc, Some(3), "{path}: {err}");
        assert!(err.contains("publication output"), "{err}");
    }
    assert_eq!(
        fs::read_to_string(repo.dir.join("src/helper.rs")).unwrap(),
        "// helper"
    );
    assert!(!repo.dir.join(ledger.as_str().unwrap()).exists());
}

#[test]
fn explicit_reviewed_override_is_bound_to_the_candidate_without_solver_credit() {
    let repo = project("reviewed-override");
    let file = repo.dir.join(".kiro/steps/ledger.jsonl");
    let append = |reason: &str, code| {
        let (rc, msg) = repo.cli(
            &[
                "record",
                "--declaration",
                &Repo::declaration_path("share"),
                "--override",
                "--reason",
                reason,
            ],
            "",
        );
        assert_eq!(rc, Some(code), "{msg}");
    };
    append(" ", 1);
    assert!(!file.exists());
    append("owner approved exception", 0);
    let bytes = fs::read(&file).unwrap();
    let row: Value = serde_json::from_slice(&bytes).unwrap();
    assert_eq!(row["result"], "overridden");
    assert_eq!(row["revision"], repo.git(&["rev-parse", "HEAD"]));
    assert!(row.get("solver").is_none());
    append("owner approved exception", 0);
    append("another reason", 1);
    assert_eq!(fs::read(&file).unwrap(), bytes);
    repo.commit(&[], "publish exception");
    let guard = || repo.cli(&["guard", "--branch", "step/share"], "");
    let (rc, msg) = guard();
    assert_eq!(rc, Some(0), "{msg}");
    assert!(msg.contains("overridden (owner approved exception)"));
    let mut forged = row;
    forged["solver"] = json!("bounded_unsat");
    repo.write(".kiro/steps/ledger.jsonl", &format!("{forged}\n"));
    repo.git(&["add", "-A"]);
    repo.git(&["commit", "--amend", "--no-edit", "-q"]);
    assert_eq!(guard().0, Some(1));
}

#[test]
fn committed_policy_still_requires_a_unique_step_when_outputs_disappear() {
    let repo = project("required-guard");
    let name = Repo::declaration_path("share");
    let step = fs::read_to_string(repo.dir.join(&name)).unwrap();
    let check = || repo.cli(&["guard", "--branch", "step/share"], "");
    repo.commit(&[(".kiro/specs/duplicate/step.json", &step)], "ambiguous");
    repo.commit(&[(".kiro/steps/ledger.jsonl", "{}")], "invalid publication");
    let (rc, msg) = check();
    assert_eq!(rc, Some(1), "{msg}");
    assert!(msg.contains("ambiguous"), "{msg}");
    repo.git(&["rm", "-q", &name, POLICY, ".kiro/specs/duplicate/step.json"]);
    repo.commit(&[], "delete review inputs");
    assert_eq!(check().0, Some(1));
    assert_eq!(repo.cli(&["guard", "--branch", "main"], "").0, Some(0));
}
