mod compare;
mod domain;
mod lower;

use serde_json::{json, Value};
use std::{fs, path::Path, process::Command};
const ROOT: &str = "/trial";
const REPO: &str = "/trial/repo";
const SOLVER: &str = "/trial/solver/usr/bin/z3";
const Z3: &str = "5def71f04f8df16e633c084f611a7cd9fbe633cd87d5016e980ee18949e769b5";
const SPEC: &str = ".kiro/specs/thresholds";
const DECL: &str = ".kiro/specs/thresholds/step.json";
const ACTIVE: &str = "/trial/active.json";

fn git(args: &[&str]) -> String {
    let output = Command::new("git")
        .args(args)
        .current_dir(REPO)
        .output()
        .unwrap();
    assert!(output.status.success(), "git {args:?}");
    String::from_utf8(output.stdout).unwrap().trim_end().into()
}
fn head(name: &str) -> String {
    git(&["rev-parse", "--verify", name])
}
fn hash(p: impl AsRef<Path>) -> String {
    let output = Command::new("sha256sum").arg(p.as_ref()).output().unwrap();
    assert!(output.status.success(), "hash");
    String::from_utf8(output.stdout).unwrap()[..64].into()
}
fn save(p: impl AsRef<Path>, v: &Value) {
    fs::write(p, serde_json::to_vec(v).unwrap()).unwrap();
}
fn load(p: impl AsRef<Path>) -> Value {
    serde_json::from_slice(&fs::read(p).unwrap()).unwrap()
}

const PLAN: &str = "/trial/selected.json";
const SCOPE: &str = "/trial/a/scope.json";
const MODULE: &str = "src/measure.rs";
const RUNTIME: &str = "/trial/runtime.sha256";

fn runtime() {
    assert!(Command::new("sha256sum")
        .current_dir(ROOT)
        .args(["--quiet", "-c", RUNTIME])
        .status()
        .unwrap()
        .success());
}
fn schedule(solver: &str) {
    assert_eq!(git(&["status", "--porcelain"]), "");
    assert_eq!(head("main:src"), "95655e5c3fdf9b054dd299498b86110635bec4c1");
    assert_eq!(head("HEAD:src"), head("main:src"));
    let src = fs::read_to_string(format!("{REPO}/{MODULE}")).unwrap();
    assert_eq!(load("/trial/a/threshold-plan.json")["incomplete"], false);
    let m = lower::Model::from(&src, &src);
    let inputs = domain::cases();
    let plan = json!({"base":head("main"),"tests":head("HEAD:tests"),"src":head("main:src"),
        "config":hash(SCOPE),"plan":hash("/trial/a/threshold-plan.json"),"engine":hash("/trial/gate"),
        "runtime":hash(RUNTIME),"solver":Z3,"smt":"required","model":m,"domain":inputs,
        "bounds":{"timeout":10,"invalid":"inconsistent counts excluded","initial":"empty call log"},
        "observations":["verdict","explanation","exit","lines","JSON","requests","judgments","counts","stderr"]});
    save(PLAN, &plan);
    assert!(
        Path::new(solver).exists() && hash(solver) == Z3,
        "blocked before edit: restore pinned Z3 from sg28/setup.sh"
    );
    runtime();
    let cfg = load(SCOPE);
    let mut run = json!({});
    for k in [
        "workers",
        "timeout_floor_s",
        "timeout_ceiling_s",
        "invalid_output_patterns",
        "runner_evidence_patterns",
    ] {
        run[k] = cfg[k].clone();
    }
    let decl = json!({"step":"thresholds","spec":"thresholds","branch":"step/thresholds","base":"main",
        "scope":cfg["files"],"language":"rust","test_paths":cfg["test_paths"],"test":cfg["test"],"run":run,
        "criteria":[{"id":"trial-effects","command":["/trial/gate","execute",hash(PLAN)]}],
        "outputs":{"evidence":format!("{SPEC}/evidence.json"),"verdict":format!("{SPEC}/verdict.json"),
                       "ledger":".kiro/steps/ledger.jsonl"}});
    save("/trial/issued.json", &decl);
}

fn validate_plan() {
    let p = load(PLAN);
    assert_eq!(p["base"], head("main"));
    assert_eq!(p["tests"], head("HEAD:tests"));
    assert_eq!(p["engine"], hash("/trial/gate"));
    assert_eq!(p["runtime"], hash(RUNTIME));
    assert_eq!(p["config"], hash(SCOPE));
    assert_eq!(p["plan"], hash("/trial/a/threshold-plan.json"));
    assert_eq!(hash(SOLVER), Z3);
    runtime();
    for path in ["Cargo.toml", "Cargo.lock", ".gitignore"] {
        assert_eq!(head(&format!("main:{path}")), head(&format!("HEAD:{path}")));
    }
    assert_eq!(
        git(&["diff", "--name-only", "main", "HEAD", "--", "src"]),
        MODULE
    );
    let decl = load("/trial/issued.json");
    assert_eq!(decl["criteria"][0]["command"][2], hash(PLAN));
    assert_eq!(git(&["show", &format!("HEAD:{DECL}")]), decl.to_string());
}

fn native(args: &[&str]) -> i32 {
    Command::new("/trial/core")
        .current_dir(REPO)
        .arg("step")
        .args(args)
        .status()
        .unwrap()
        .code()
        .unwrap_or(2)
}
fn inventory(dir: &Path) -> Value {
    let mut files = json!({});
    for entry in fs::read_dir(dir).unwrap() {
        let f = entry.unwrap();
        assert!(f.file_type().unwrap().is_file());
        files[f.file_name().to_str().unwrap()] = json!(hash(f.path()));
    }
    files
}
fn directory(p: &Value) -> std::path::PathBuf {
    Path::new("/trial/out").join(p["attempt"].as_str().unwrap())
}
fn start(label: &str) -> Value {
    assert!(label.chars().all(|c| c.is_ascii_alphanumeric() || c == '-'));
    let state = json!({"revision":head("HEAD"),"base":head("main"),"plan":hash(PLAN),
        "attempt":label,"previous":fs::read(ACTIVE).ok().map(|_|hash(ACTIVE))});
    save(ACTIVE, &state);
    let path = directory(&state);
    fs::create_dir(&path).unwrap();
    save(path.join("start.json"), &state);
    state
}
fn execute(key: &str) -> i32 {
    let p = load(ACTIVE);
    validate_plan();
    assert_eq!(p["revision"], head("HEAD"));
    assert_eq!(p["plan"], key);
    assert_eq!(key, hash(PLAN));
    let out = directory(&p);
    assert_eq!(inventory(&out).as_object().unwrap().len(), 1);
    let pass = compare::run(&out, &head("main"), &head("HEAD"), false);
    assert_eq!(load(ACTIVE), p);
    let seal = json!({"attempt":p,"passed":pass,"files":inventory(&out)});
    save("/trial/checked.json", &seal);
    i32::from(!pass)
}
fn spec() -> std::path::PathBuf {
    Path::new(REPO).join(SPEC)
}

fn seal(mut state: Value) {
    let out = directory(&state);
    let checked = load("/trial/checked.json");
    assert_eq!(load(ACTIVE), state);
    assert_eq!(checked["attempt"], state);
    assert_eq!(checked["files"], inventory(&out));
    assert_eq!(checked["passed"], true);
    let verdict = load(spec().join("verdict.json"));
    assert_eq!(verdict["result"], "accepted");
    assert_eq!(verdict["revision"], state["revision"]);
    assert_eq!(verdict["base"], state["base"]);
    let receipt = load(out.join("receipt.json"));
    assert_eq!(receipt["answer"], "unsat");
    assert_eq!(receipt["revision"], state["revision"]);
    assert_eq!(receipt["cases"], domain::cases().len());
    assert_eq!(
        fs::read_to_string(out.join("query.out")).unwrap(),
        "unsat\n"
    );
    for name in ["start.json", "receipt.json", "query.smt2", "query.out"] {
        fs::copy(out.join(name), spec().join(name)).unwrap();
    }
    fs::copy(PLAN, spec().join("selected.json")).unwrap();
    save(spec().join("captures.json"), &checked);
    state["captures"] = checked["files"].clone();
    state["files"] = inventory(&spec());
    save(out.with_extension("seal"), &state);
    save(ACTIVE, &state);
}

fn check(id: &str, interrupt: bool) -> i32 {
    let state = start(id);
    validate_plan();
    assert_eq!(git(&["branch", "--show-current"]), "step/thresholds");
    assert!(git(&["status", "--porcelain"]).is_empty());
    assert_eq!(inventory(&spec()).as_object().unwrap().len(), 1);
    if interrupt {
        return 2;
    }
    let work = format!("{ROOT}/check-{id}");
    let status = native(&[
        "check",
        "--repo",
        REPO,
        "--declaration",
        DECL,
        "--work",
        &work,
    ]);
    if status == 0 {
        seal(state);
    }
    status
}

fn committed(commit: &str, state: &Value) -> Result<(), String> {
    if git(&["show", "-s", "--format=%P", commit]) != state["revision"] {
        return Err("wrong parent".into());
    }
    let names = state["files"].as_object().unwrap();
    let listed = git(&["ls-tree", "-r", "--name-only", commit, "--", SPEC]);
    if listed.lines().count() != names.len() {
        return Err("changed inventory".into());
    }
    for name in names.keys() {
        let object = format!("{commit}:{SPEC}/{name}");
        let bytes = Command::new("git")
            .current_dir(REPO)
            .args(["show", &object])
            .output()
            .unwrap();
        if !bytes.status.success() {
            return Err(format!("missing {name}"));
        }
        fs::write("/trial/blob", bytes.stdout).unwrap();
        if hash("/trial/blob") != names[name] {
            return Err(format!("changed {name}"));
        }
    }
    Ok(())
}

fn current() -> Result<Value, String> {
    let state = load(ACTIVE);
    if state["files"].is_null() {
        return Err("incomplete check".into());
    }
    let out = directory(&state);
    if state != load(out.with_extension("seal")) {
        return Err("unmatched attempt".into());
    }
    if state["captures"] != inventory(&out) {
        return Err("changed captures".into());
    }
    if state["plan"] != hash(PLAN) || state["base"] != head("main") {
        return Err("changed selection".into());
    }
    let plan = load(PLAN);
    if plan["runtime"] != hash(RUNTIME) || plan["engine"] != hash("/trial/gate") {
        return Err("runtime changed".into());
    }
    runtime();
    Ok(state)
}

fn publish(revision: Option<&String>) -> Result<i32, String> {
    let state = current()?;
    if let Some(id) = revision {
        let commit = head(id);
        committed(&commit, &state)?;
        Ok(native(&[
            "guard",
            "--repo",
            REPO,
            "--branch",
            "step/thresholds",
            "--revision",
            &commit,
        ]))
    } else {
        if state["revision"] != head("HEAD") {
            return Err("wrong revision".into());
        }
        if state["files"] != inventory(&spec()) {
            return Err("changed inventory".into());
        }
        Ok(native(&["record", "--repo", REPO, "--declaration", DECL]))
    }
}

fn refuse(reason: String) -> i32 {
    eprintln!("refused {reason}");
    1
}

fn main() {
    let args: Vec<_> = std::env::args().collect();
    let status = match args[1].as_str() {
        "plan" => {
            schedule(&args[2]);
            0
        }
        "check" => check(&args[2], false),
        "interrupt" => check(&args[2], true),
        "execute" => execute(&args[2]),
        "record" => publish(None).unwrap_or_else(refuse),
        "guard" => publish(Some(&args[2])).unwrap_or_else(refuse),
        "probe" => {
            let out = Path::new("/trial/out").join(&args[2]);
            fs::create_dir(&out).unwrap();
            validate_plan();
            i32::from(!compare::run(
                &out,
                &head("main"),
                &head("HEAD"),
                args[2] == "shared",
            ))
        }
        _ => panic!("command"),
    };
    std::process::exit(status)
}
