//! An observed check never substitutes a test exit for an observation.
use super::{evidence, Attempt, Context, Review};
use crate::adapters::ordered::{Contract, Invocation};
use crate::specimen_runner::sha256_hex_bytes as sha;
use crate::step::{
    check::CheckArgs,
    ledger,
    verdict::{Verdict, ACCEPTED, NOT_JUDGED, REFUSED},
};
use serde_json::{json, Value};
use std::fs;

type R<T> = Result<T, String>;
fn io(e: std::io::Error) -> String {
    e.to_string()
}
fn digest(v: &Value) -> String {
    sha(v.to_string().as_bytes())
}
#[path = "observation_plan.rs"]
mod planning;
pub(in crate::step) use planning::plan;
use planning::{select, Selection};
#[path = "observation_arm.rs"]
mod arm;
#[path = "observation_repair.rs"]
mod repair;

fn planned(c: &Context, args: &CheckArgs, a: &Attempt) -> R<Selection> {
    if repair::latest(c, None)?.as_deref() != a.prior() {
        return Err("refusal changed".into());
    }
    let s = select(c, a.prior())?;
    let plan = evidence::disk(&args.work, "obligation.json")?;
    if args.workers.is_some_and(|n| n != 1)
        || a.plan() != Some(&digest(&s.plan))
        || sha(&plan) != digest(&s.plan)
    {
        return Err("missing or stale single-worker observation plan".into());
    }
    if c.declaration.revisions(&c.repo)? != c.revisions
        || ledger::predecessor(c)? != ledger::working(c)?
    {
        return Err("revisions or ledger changed".into());
    }
    arm::tools(c, &s)?;
    Ok(s)
}

fn ordinary_data(c: &Context, local: &CheckArgs, v: &Verdict) -> R<Value> {
    let mut files = json!({});
    for (name, hash) in &v.generated {
        let bytes = match name.as_str() {
            "criteria.json" => evidence::disk(&c.repo, &c.declaration.outputs.evidence)?,
            "base-run.json" | "step-run.json" => evidence::disk(&local.work, name)?,
            _ => return Err(format!("unexpected generated file {name}")),
        };
        if sha(&bytes) != *hash {
            return Err(format!("changed generated file {name}"));
        }
        files[name] = Value::String(String::from_utf8(bytes).map_err(|e| e.to_string())?);
    }
    Ok(files)
}

pub(in crate::step) fn judge(
    c: &Context,
    args: &CheckArgs,
    local: &CheckArgs,
    a: &Attempt,
    v: &mut Verdict,
    ordinary: impl FnOnce(&CheckArgs, &mut Verdict) -> R<()>,
) -> R<()> {
    let mut doc = json!({"receipt":"ordered-check-v1","run":a.run(),"plan_sha256":a.plan(),"observations":{}});
    let mut gaps = Vec::new();
    match planned(c, args, a) {
        Err(e) => gaps.push(e),
        Ok(s) => {
            doc["plan"] = s.plan.clone();
            if v.result == ACCEPTED {
                if let Err(e) = ordinary(local, v) {
                    v.not_judged("tests and fault runs", e);
                }
            }
            match ordinary_data(c, local, v) {
                Ok(files) => doc["ordinary"] = files,
                Err(e) => gaps.push(e),
            }
            for side in ["base", "step"] {
                let arm = arm::observe(c, &s, local, a.run(), side);
                if arm["open"] != json!([]) {
                    gaps.push(format!("{side}: {}", arm["open"]));
                }
                doc["observations"][side] = arm;
            }
            if let Err(e) = repair::control(c, &s, local, a, &mut doc) {
                gaps.push(e);
            }
            if let Err(e) = planned(c, args, a) {
                gaps.push(e);
            }
        }
    }
    decide(v, &mut doc, gaps);
    persist(c, a, v, &doc)
}
fn decide(v: &mut Verdict, doc: &mut Value, mut gaps: Vec<String>) {
    let obs = &doc["observations"];
    let valid =
        obs["base"].get("difference") == Some(&Value::Null) && obs["base"]["calls"][0]["exit"] == 0;
    if !valid {
        gaps.push("missing or divergent original observations".into());
    }
    if v.result != ACCEPTED {
        gaps.push("ordinary checks did not pass".into());
    }
    if !gaps.is_empty() {
        v.not_judged("observations", gaps.join(", "));
    } else {
        v.pass(
            "observations",
            "reviewed ordered states on one input, no model",
        );
    }
    if let Some(i) = obs["step"]["difference"].as_u64().filter(|_| valid) {
        v.settle(
            "concrete replay",
            vec![format!("observable difference at state {i}")],
            "",
        );
        v.result = REFUSED;
        doc["first"] = json!(i);
    }
    doc["open"] = json!(gaps);
}

fn persist(c: &Context, a: &Attempt, v: &mut Verdict, doc: &Value) -> R<()> {
    let outputs = &c.declaration.outputs;
    let manifest = doc.to_string();
    evidence::put(&c.repo, &outputs.evidence, manifest.as_bytes(), false)?;
    if v.result == ACCEPTED {
        v.not_judged("publication", "observed publication withheld");
    }
    let mut handoff = repair::handoff(doc);
    v.comparison = Some(
        json!({"status":"no-model","handoff":handoff,"bounds":doc["plan"]["contract"],"run":a.run(),"plan_sha256":a.plan(),
        "manifest_sha256":digest(doc),"publication":"withheld","open":doc["open"],"first":doc["first"]}),
    );
    let bytes = serde_json::to_vec_pretty(v).map_err(|e| e.to_string())?;
    evidence::put(&c.repo, &outputs.verdict, &bytes, false)?;
    handoff["verdict"] = json!(sha(&bytes));
    a.finish(
        if v.result == REFUSED {
            REFUSED
        } else {
            NOT_JUDGED
        },
        &v.reasons,
        None,
        Some(handoff),
    )
}
