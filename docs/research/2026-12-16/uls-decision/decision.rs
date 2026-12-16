// Only the visibility of the private combiner changes in the disposable export.
use lesscode_core::{
    jsonval::from_serde,
    recording::first_diff,
    step::{
        context::Context,
        declaration::{Declaration, Revisions},
        reviewed_check::finish,
        verdict::Verdict,
    },
};
use serde_json::{json, Value};
use std::io::{self, BufRead};

fn verdict(q: &Value) -> Verdict {
    let c = Context {
        repo: ".".into(),
        path: "step.json".into(),
        declaration: Declaration::parse(&serde_json::to_vec(&q["step"]).unwrap()).unwrap(),
        revisions: Revisions { base: "base".into(), step: "candidate".into() },
        base_tree: Default::default(),
        step_tree: Default::default(),
    };
    Verdict::new(&c)
}

fn main() {
    for line in io::stdin().lock().lines() {
        let q: Value = serde_json::from_str(&line.unwrap()).unwrap();
        let mut ordinary = verdict(&q);
        let mut reviewed = verdict(&q);
        let mut report = json!({"status":"inconclusive"});
        let issues = q["issues"].as_array().unwrap();
        if issues.is_empty() {
            if let Some(detail) = first_diff(&from_serde(&q["before"]), &from_serde(&q["after"]), "") {
                ordinary.settle("concrete replay", vec![detail.clone()], "");
                report["first"] = json!({"case": q["case"], "observation": detail, "event": q["index"]});
            } else {
                ordinary.pass("concrete replay", "equal sample");
            }
        }
        let reason = json!({"gap":q["gap"], "metadata":q["metadata"], "issues":issues}).to_string();
        ordinary.not_judged("dispatch", &reason);
        let previous = reviewed.result;
        finish(&mut reviewed, &mut report, previous, Err(reason));
        println!("{}", json!({
            "case": q["case"], "ordinary": ordinary.result, "ordinary_checks": ordinary.checks,
            "reviewed": reviewed.result, "reviewed_checks": reviewed.checks,
            "exit": reviewed.exit_code(), "first":report["first"]
        }));
    }
}
