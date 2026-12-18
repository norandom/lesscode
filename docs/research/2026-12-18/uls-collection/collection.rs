use super::{context::Context, observation::Contract, verdict::{CriterionEvidence, Verdict}};
use crate::adapters::driver::{config::RunConfig, process};
use crate::specimen_runner::sha256_hex_bytes as digest;
use serde_json::{json, Value};
use std::{fs, path::Path, time::Duration};

pub fn worker(cfg: &RunConfig, tree: &Path, plain: &str) -> Option<Value> {
    let run = cfg.env.get("ULS_RUN")?;
    let side = cfg.env.get("ULS_SIDE")?;
    let mut files = Vec::new();
    for file in ["observe.py","runner.sh","trace.mjs","controls.py","measure.py","common.py"] {
        files.extend(fs::read(Path::new("/kit").join(file)).ok()?);
    }
    let adapter = digest(&files);
    if cfg.env.get("ULS_ADAPTER")? != &adapter { return None; }
    let cmd = ["python3","-B","/kit/observe.py"].map(String::from);
    let result = process::run(&cmd,tree,&cfg.env,Duration::from_secs(cfg.timeout_ceiling_s));
    let report: Value = serde_json::from_str(&result.output)
        .unwrap_or_else(|_| json!({"error": result.output}));
    let outputs: Vec<_> = plain.split("AMP>").skip(1)
        .filter_map(|s| s.split_once("<END").map(|(x,_)| x)).collect();
    Some(json!({"run":run,"side":side,"adapter":adapter,"plain":outputs,
        "output_sha256":digest(plain.as_bytes()),"ok":result.passed(),"report":report}))
}

fn requirement(ok: bool, why: &str) -> Result<(),String> {
    if ok {Ok(())} else {Err(why.into())}
}

pub fn validate(rule: &Value, run: &Value, obs: &Value, expected: &str) -> Result<(),String> {
    requirement(obs["receipt"]=="worker-observation-v2" && obs["plan"]==rule["plan"]
        && run.is_string() && obs["run"]==*run, "missing worker selection")?;
    for side in ["base","step"] {
        let data = &obs[side];
        let raw = data["receipt"].as_str().ok_or("missing mutation run")?;
        requirement(digest(raw.as_bytes())==data["sha256"], "changed mutation run")?;
        let r: Value = serde_json::from_str(raw).map_err(|_|"invalid mutation run")?;
        let w = &r["workers"][0];
        let event = &w["collection"];
        let report = &event["report"];
        requirement(r["pack_sha256"]==rule["pack"] && r["config_sha256"].is_string()
            && r["test_files_sha256"].is_string() && r["workers"].as_array().is_some_and(|a|a.len()==1)
            && w["worker"]==1 && w["closing_baseline_passed"]==true
            && event["run"]==*run && event["side"]==side && event["adapter"]==rule["adapter"]
            && event["ok"]==true && event["plain"]==json!([expected])
            && event["output_sha256"].is_string(), "missing or inconsistent closing execution")?;
        let op = rule["op"].as_str().ok_or("missing operation")?;
        requirement(report["run"]==*run && report["side"]==side && report["plan"]==rule["plan"]
            && report["files"]==rule["files"] && report["files"][op]==r["source_files_sha256"][op]
            && report["actual"]==expected && report["events"]==rule["events"]
            && report["loaded"].as_object().is_some_and(|a| !a.is_empty() && a.values()
                .all(|v|v.as_str().is_some_and(|s|s.len()==64))),
            "worker plan, loaded artifacts or calls disagree")?;
        if !rule["cross"].is_null() {
            requirement(report["cross"]["observed"]==rule["cross"]
                && report["cross"]["loads"].as_array().is_some_and(|a|a.len()>=2),
                "crossing changed")?;
        }
        let mutations = r["mutants"].as_array().ok_or("missing mutations")?;
        requirement(r["incomplete"]==false && r["void"].is_null() && !mutations.is_empty()
            && mutations.iter().all(|m| matches!(m["class"].as_str(),Some("killed"|"survived"))
                && m["worker"]==1 && m["reused_from"].is_null() && m["sha256"].is_string()),
                "required mutation unresolved")?;
    }
    Ok(())
}

pub fn collect(c: &Context, contract: &Contract, rule: &Value, work: &Path,
               v: &mut Verdict) -> Result<(),String> {
    let expected = contract.expected(&c.repo,&c.step_tree).ok_or("missing reference")?;
    let mut obs = json!({"receipt":"worker-observation-v2","run":v.run,"plan":rule["plan"]});
    for side in ["base","step"] {
        let file = format!("{side}-run.json");
        let raw = fs::read_to_string(work.join(&file)).map_err(|e|e.to_string())?;
        obs[side] = json!({"receipt":raw,"sha256":v.generated.get(&file)});
    }
    let result = validate(rule,&json!(v.run),&obs,expected.trim_end_matches('\n'));
    let passed = result.is_ok();
    match result {
        Ok(()) => v.pass("worker", "both closing runs, observations and mutations verified"),
        Err(why) if why=="crossing changed" =>
            v.settle("worker",vec![why],""),
        Err(why) => v.not_judged("worker",why),
    }
    let row = &c.declaration.criteria[0];
    v.write_evidence(c,vec![CriterionEvidence {observation:Some(obs),id:row.id.clone(),
        command:row.command.clone(),exit_code:Some(if passed {0} else {1}),passed}])
}
