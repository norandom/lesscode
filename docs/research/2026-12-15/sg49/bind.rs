// Disposable adapter. The clean selection checkout is separate from the step.
use serde_json::{json, Value};
use std::process::Command;

type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;
const REPO: &str = "/trial/reply";
const SELECTION: &str = "/trial/selection";
const PLAN: &str = "/trial/current.json";
const PROFILE: &str = "/trial/results/reply.json";
const DECLARATION: &str = ".kiro/specs/replies/step.json";
const SOLVER: &str = "/trial/solver/usr/bin/z3";

fn output(dir: &str, program: &str, args: &[&str]) -> Result<String> {
    let result = Command::new(program).args(args).current_dir(dir).output()?;
    if !result.status.success() {
        eprint!("{}", String::from_utf8_lossy(&result.stdout));
        return Err(String::from_utf8_lossy(&result.stderr)
            .trim()
            .to_owned()
            .into());
    }
    Ok(String::from_utf8(result.stdout)?.trim_end().to_owned())
}

fn git(rev: &str) -> Result<String> {
    output(REPO, "git", &["rev-parse", "--verify", rev])
}

fn digest(path: &str) -> Result<String> {
    let line = output("/trial", "sha256sum", &[path])?;
    Ok(line
        .split_whitespace()
        .next()
        .ok_or("missing hash")?
        .to_owned())
}

fn qualify() -> Result<Value> {
    if digest(PROFILE)? != "e63388c6267e48889ad3da780c4b9970cf8952d81afa3c8c795f6c4120a6e4bf" {
        return Err("unreviewed profile".into());
    }
    let raw = output(SELECTION, "/trial/schedule", &[PROFILE, SOLVER, PLAN])?;
    let plan: Value = serde_json::from_str(&raw)?;
    if plan["adapter"] != "reply-effects" || plan["smt"] != "required" {
        return Err("no supported comparison".into());
    }
    if git("main")? != "5447a3166a56d89194de1671ca7b0675ac8fbed6" {
        return Err("reference moved".into());
    }
    for path in ["src", "Cargo.toml", "Cargo.lock"] {
        if plan["inputs"][path] != git(&format!("main:{path}"))? {
            return Err(format!("reference mismatch {path}").into());
        }
    }
    if plan["inputs"]["tests"] != git("HEAD:tests")? {
        return Err("test selection stale".into());
    }
    Ok(plan)
}

fn declaration() -> Result<Value> {
    let plan = qualify()?;
    if digest("adapter.sha256")?
        != "9c969456b71371d94c4cd938b2e7798fd68ae5fdf7bda4bb55ca1b3187e62f57"
    {
        return Err("adapter inputs changed".into());
    }
    output("/trial", "sha256sum", &["--quiet", "-c", "adapter.sha256"])?;
    let raw = output(SELECTION, "/trial/discover", &["with_repairs"])?;
    let cfg: Value = serde_json::from_str(&raw)?;
    if cfg["test"] != plan["ordinary"] {
        return Err("runner mismatch".into());
    }
    let mut run = json!({});
    for key in [
        "workers",
        "timeout_floor_s",
        "timeout_ceiling_s",
        "invalid_output_patterns",
        "runner_evidence_patterns",
    ] {
        run[key] = cfg[key].clone();
    }
    let command = json!([
        "/trial/bind",
        "execute",
        digest(PLAN)?,
        digest("adapter.sha256")?,
        digest("bind")?
    ]);
    Ok(json!({
        "step":"replies", "spec":"replies", "branch":"step/replies", "base":"main",
        "scope":cfg["files"], "language":cfg["language"], "test_paths":cfg["test_paths"],
        "test":plan["ordinary"], "run":run,
        "criteria":[{"id":plan["adapter"],"command":command}],
        "outputs":{"verdict":".kiro/specs/replies/verdict.json",
                   "evidence":".kiro/specs/replies/evidence.json","ledger":".kiro/steps/ledger.jsonl"}
    }))
}

fn committed(expected: &Value) -> Result<()> {
    let path = format!("HEAD:{DECLARATION}");
    let stored = output(REPO, "git", &["show", &path])?;
    if serde_json::from_str::<Value>(&stored)? != *expected {
        return Err("committed declaration differs from selection".into());
    }
    let branch = output(REPO, "git", &["branch", "--show-current"])?;
    if branch != "step/replies" || git("HEAD")? != git("step/replies")? {
        return Err("wrong step".into());
    }
    for path in ["Cargo.toml", "Cargo.lock"] {
        if git(&format!("HEAD:{path}"))? != git(&format!("main:{path}"))? {
            return Err("build inputs changed".into());
        }
    }
    Ok(())
}

fn execute(args: &[String], expected: &Value) -> Result<()> {
    committed(expected)?;
    if json!(args) != expected["criteria"][0]["command"] {
        return Err("stale invocation".into());
    }
    let status = Command::new("python3")
        .args(["-B", "/trial/criterion.py"])
        .status()?;
    std::process::exit(status.code().unwrap_or(1))
}

fn check(work: &str, expected: &Value) -> Result<()> {
    committed(expected)?;
    let status = Command::new("/trial/core")
        .current_dir(REPO)
        .args([
            "step",
            "check",
            "--repo",
            REPO,
            "--declaration",
            DECLARATION,
            "--work",
            work,
        ])
        .status()?;
    std::process::exit(status.code().unwrap_or(1))
}

fn main() -> Result<()> {
    let args: Vec<_> = std::env::args().collect();
    let expected = declaration()?;
    match args.get(1).map(String::as_str) {
        Some("issue") => println!("{}", serde_json::to_string_pretty(&expected)?),
        Some("check") => check(args.get(2).ok_or("work directory")?, &expected)?,
        Some("execute") => execute(&args, &expected)?,
        _ => return Err("expected issue, check or execute".into()),
    }
    Ok(())
}
