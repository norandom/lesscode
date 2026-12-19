//! Exercise the public commands, including the driver launching a real process.
mod step_support;
use lesscode_core::specimen_runner::sha256_hex_bytes as sha;
use serde_json::{json, Value};
use std::{env, fs, io::Write, process::Command};
use step_support::{Repo, APP};

const SOURCE: &str = "src/app.py";
const TEST: &str = "tests/expect.txt";
const SPEC: &str = ".kiro/specs/observed/step.json";
const OUT: &str = ".kiro/specs/observed/evidence.json";
const VERDICT: &str = ".kiro/specs/observed/verdict.json";
const REGRESSION: &str = "if a > 3:\nstate.total = a\n";

// Reuse this binary as the fixture's test command, including on hosts with
// no project runtime. Read both files from the actual mutation workspace.
#[test]
fn worker() {
    let Ok(mode) = fs::read_to_string("worker") else {
        return;
    };
    let app = fs::read_to_string(SOURCE).unwrap();
    let test = fs::read_to_string(TEST).unwrap();
    let ok = test.lines().all(|l| app.contains(l));
    if let Ok(path) = env::var("LESSCODE_EVENTS") {
        let mut f = fs::OpenOptions::new()
            .append(true)
            .create(true)
            .open(path)
            .unwrap();
        let state = if app.contains("state.total = a") {
            2
        } else {
            0
        };
        let row = json!({"worker":format!("{}-{}",std::process::id(),f.metadata().unwrap().len()),
            "attempt":env::var("LESSCODE_ATTEMPT").unwrap(),"entry":"step",
            "test":[TEST,sha(test.as_bytes())],"loaded":[SOURCE,sha(app.as_bytes())],
            "input":2,"initial":0,"provider":"app","states":[state],"exit":if ok{0}else{1}});
        if mode != "silent" {
            writeln!(f, "{row}").unwrap();
        }
    }
    if !ok {
        std::process::exit(1);
    }
}

struct Case {
    r: Repo,
    base: String,
}
impl Case {
    fn new(name: &str, mode: &str) -> Self {
        let r = Repo::new(name);
        let exe = env::current_exe().unwrap();
        let mut d = json!({"step":"observed","spec":"observed","branch":"main","language":"python",
            "observer":"ordered-state-v1","scope":[SOURCE,"src/other.py"],"test_paths":[TEST],
            "test":[exe,"--exact","worker"],"focus":{SOURCE:["step"]},
            "run":{"timeout_floor_s":5,"timeout_ceiling_s":10,"workers":1},
            "outputs":{"evidence":OUT,"verdict":VERDICT,"ledger":".kiro/steps/ledger.jsonl"}});
        let oracle = json!({"source":SOURCE,"test":TEST,"input":2,"initial":0,"states":[2],
            "entry":"step","provider":"app","mutation":1,"assumptions":["integer input"],
            "declaration_sha256":sha(d.to_string().as_bytes()),"regression_sha256":sha(REGRESSION.as_bytes())});
        let policy = json!([{"schema":2,"branch":"main","step":"observed","observer":"ordered-state-v1",
            "sources":[SOURCE,"src/other.py"],"tests":[TEST],"build_inputs":["worker"],"observer_source":"worker",
            "projection":"contract.json","tools":{(exe.to_str().unwrap()):sha(&fs::read(&exe).unwrap()),"worker":sha(mode.as_bytes())},
            "pairs":[{"component":"app","location":SOURCE,"language":"python","crossing":false,"observations":["ordered-state"]}]}]);
        let base = r.commit(
            &[
                ("worker", mode),
                ("src/other.py", "def other():\n    return 17\n"),
                ("contract.json", &oracle.to_string()),
                (".kiro/observers.json", &policy.to_string()),
            ],
            "review",
        );
        d["base"] = json!(base);
        r.commit(&[(SPEC, &d.to_string())], "declare");
        Self { r, base }
    }
    fn run(&self, cmd: &str, code: i32) -> String {
        let mut p = Command::new(&self.r.binary);
        p.current_dir(&self.r.dir)
            .env("LESSCODE_REVIEW_REVISION", &self.base)
            .args(["step", cmd, "--declaration", SPEC]);
        if matches!(cmd, "plan" | "check") {
            p.arg("--work").arg(&self.r.work);
        }
        if cmd == "plan" {
            p.arg("--out").arg(self.r.work.with_extension("json"));
        }
        let result = p.output().unwrap();
        let text = format!(
            "{}{}",
            String::from_utf8_lossy(&result.stdout),
            String::from_utf8_lossy(&result.stderr)
        );
        assert_eq!(result.status.code(), Some(code), "{cmd}: {text}");
        text
    }
    fn read(&self, name: &str) -> Value {
        serde_json::from_slice(&fs::read(self.r.dir.join(name)).unwrap()).unwrap()
    }
    fn change(&self, source: &str) {
        self.r.git(&["clean", "-fdq"]);
        self.r.commit(&[(SOURCE, source)], "change");
    }
}

#[test]
fn clean_equivalent_and_stale_runs() {
    let mut c = Case::new("observed", "active");
    c.run("plan", 0);
    let status = c.run("check", 0);
    let first = c.read(OUT);
    assert_eq!(first["open"], json!([]), "{status}");
    assert_eq!(
        first["observations"]["step"]["calls"]
            .as_array()
            .unwrap()
            .len(),
        3
    );
    c.change(&APP.replace("return b", "return  b"));
    assert!(c.run("check", 2).contains("stale"));
    c.r.work.set_file_name("equivalent");
    c.run("plan", 0);
    let status = c.run("check", 0);
    let next = c.read(OUT);
    assert_eq!(next["open"], json!([]), "{status}");
    assert_ne!(first["run"], next["run"]);
    c.r.write("worker", "different");
    assert!(c.run("check", 2).contains("changed observation tool"));
}

#[test]
fn absent_events_keep_the_exact_artifact() {
    let c = Case::new("observed-gap", "silent");
    c.run("plan", 0);
    c.run("check", 2);
    let v = c.read(OUT);
    assert_ne!(v["open"], json!([]));
    let side = &v["observations"]["step"];
    assert_eq!(
        sha(side["artifact"].as_str().unwrap().as_bytes()),
        side["receipt_sha256"]
    );
}

#[test]
fn ordinary_pass_cannot_hide_a_difference() {
    let c = Case::new("observed-fault", "active");
    c.change(&APP.replace("state.total = a", "state.total = 0"));
    c.run("plan", 0);
    let status = c.run("check", 1);
    let v = c.read(OUT);
    assert_eq!(v["first"], 0, "{status}");
    assert_eq!(v["open"], json!([]), "{status}");
    assert_eq!(c.read(VERDICT)["comparison"]["status"], "no-model");
}

#[test]
fn observation_preserves_exact_bytes_and_incomplete_runs() {
    use lesscode_core::step::observed_run::{capture, Capture};
    let p = Repo::new("capture");
    let snapshot = lesscode_core::scope::discovery::inventory::read(&p.dir, None)
        .unwrap()
        .snapshot;
    fs::create_dir(&p.work).unwrap();
    let configuration = |args: &[&str]| {
        let mut test = vec![
            step_support::toy(),
            "--file".into(),
            SOURCE.into(),
            "--expect".into(),
            "if a > 3:".into(),
        ];
        test.extend(args.iter().map(|x| x.to_string()));
        json!({"language":"python","source_root":p.dir,"test_paths":[TEST],"files":[SOURCE],
            "test":test,"expect_snapshot":snapshot})
    };
    let config = configuration(&[]);
    let side = p.work.join("reference");
    let run = capture(&config, &side, vec![1]).unwrap();
    assert_eq!(run.outcome, Ok(0));
    assert!(run.open_kills().is_empty(), "{:?}", run.open_kills());
    let mut data = fs::read(side.join("receipt.json")).unwrap();
    assert_eq!(data, run.artifact().as_bytes());
    let receipt = Capture::read(&data, run.digest()).unwrap();
    assert_eq!(receipt["review"]["planned"][0]["number"], 1);
    assert_eq!(receipt["mutants"].as_array().unwrap().len(), 1);
    assert!(receipt["mutants"][0]["reused_from"].is_null());
    data.push(b' ');
    assert_eq!(serde_json::from_slice::<Value>(&data).unwrap(), receipt);
    assert!(Capture::read(&data, run.digest()).is_err());
    assert!(capture(&config, &side, vec![1]).is_err());
    let failed = capture(
        &configuration(&["--expect", "absent"]),
        &p.work.join("failed"),
        vec![1],
    )
    .unwrap();
    assert!(failed.outcome.is_err());
    assert!(failed
        .open_kills()
        .iter()
        .any(|gap| gap.contains("was not run")));
    let evidence = Capture::read(failed.artifact().as_bytes(), failed.digest()).unwrap();
    assert_eq!(evidence["review"]["unexecuted"], json!([1]));
    let mut timeout = configuration(&["--missing-exit", "137"]);
    timeout["timeout_exit_codes"] = json!([137]);
    let timed = capture(&timeout, &p.work.join("timeout"), vec![1]).unwrap();
    assert_eq!(timed.outcome, Ok(0));
    assert!(timed.open_kills().iter().any(|gap| gap.contains("timeout")));
    let receipt = Capture::read(timed.artifact().as_bytes(), timed.digest()).unwrap();
    assert_eq!(receipt["mutants"][0]["class"], "timeout");
    let mut absent = config.clone();
    absent["test_paths"] = json!(["absent"]);
    assert!(capture(&absent, &p.work.join("absent"), vec![]).is_err());
    fs::write(p.dir.join(TEST), "changed").unwrap();
    let stale = p.work.join("stale");
    assert!(capture(&config, &stale, vec![1]).is_err());
    assert!(!stale.exists());
    assert_eq!(fs::read_to_string(p.dir.join(SOURCE)).unwrap(), APP);
}

#[test]
fn repair_replays_both_faults_with_the_new_test() {
    let mut c = Case::new("observed-repair", "active");
    let mut ids = Vec::new();
    for fault in ["0", "7"] {
        c.change(&APP.replace("state.total = a", &format!("state.total = {fault}")));
        c.r.work.set_file_name(fault);
        c.run("plan", 0);
        c.run("check", 1);
        let v = c.read(VERDICT);
        let report = &v["comparison"];
        ids.push(report["run"].clone());
        let w = &report["handoff"]["witnesses"][0];
        assert_eq!(w["run"], ids[0]);
        assert_eq!(w["input"], 2);
        assert_eq!(w["prior"], 0);
        assert_eq!(w["first"], 0);
        assert_eq!(w["reference"], json!([2]));
        assert_eq!(w["observed"], json!([0]));
    }
    c.r.git(&["clean", "-fdq"]);
    c.r.commit(&[(TEST, REGRESSION)], "protect");
    c.change(APP);
    assert!(c.run("check", 2).contains("stale"));
    c.r.work.set_file_name("protected");
    c.run("plan", 0);
    let response = c.run("check", 0);
    let doc = c.read(OUT);
    assert_eq!(doc["open"], json!([]), "{response}");
    assert_eq!(doc["plan"]["prior_refusal"], ids[1]);
    for id in ids {
        assert_eq!(doc["controls"][id.as_str().unwrap()]["calls"][0]["exit"], 1);
    }
}

#[path = "step_support/observed_publication.rs"]
mod publication;
