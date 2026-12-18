//! An editing agent can reproduce a failure without guessing which input,
//! revision or plan was used. Keep observations separate from size decisions.
use super::{Attempt, CheckArgs, Context, Verdict, REFUSED};
use crate::adapters::driver::{measure::measure, registry::embedded};
use crate::adapters::trial_thresholds::effects;
use serde_json::{json, Value};

fn change(values: [usize; 2]) -> Value {
    let [before, after] = values;
    json!({"before":before, "after":after, "delta":after as i64 - before as i64,
        "percent":if before == 0 { None } else { Some(100.0 * (after as f64 - before as f64) / before as f64) }})
}

fn costs(c: &Context, verdict: &Verdict) -> Result<Value, String> {
    let pack = embedded(&c.declaration.language).map_err(|e| e.to_string())?;
    let path = effects::MEASURE;
    let helpers = |tree| {
        let text = c.text(tree, path)?;
        measure(pack, path, effects::helpers(&text)?)
    };
    let a = helpers(&c.base_tree)?;
    let b = helpers(&c.step_tree)?;
    Ok(json!({
        "target":{"path":path,"region":"comparison helpers",
            "tokens":change([a.tokens,b.tokens]),"nodes":change([a.nodes,b.nodes])},
        "scope":{"files":c.declaration.scope,
            "tokens":change(verdict.size.tokens),"nodes":change(verdict.size.nodes)}
    }))
}

fn previous(c: &Context, attempt: &Attempt) -> Result<Vec<Value>, String> {
    let Some(id) = attempt.prior() else {
        return Ok(Vec::new());
    };
    let prior = Attempt::refusal(c, id)?;
    if prior["base"] != c.revisions.base {
        return Ok(Vec::new());
    }
    prior["witnesses"]
        .as_array()
        .cloned()
        .ok_or_else(|| "missing witness history".into())
}

pub(super) fn require_pin(
    c: &Context,
    attempt: &Attempt,
    protection: &Value,
) -> Result<(), String> {
    let cases = previous(c, attempt)?;
    let Some(last) = cases.last() else {
        return Ok(());
    };
    if last["candidate"] != c.revisions.step && last["run"] != protection["identity"]["refusal"] {
        return Err(format!(
            "refresh the plan with --protect-refusal {}",
            last["run"]
        ));
    }
    Ok(())
}

fn history(c: &Context, attempt: &Attempt, report: &Value) -> Result<Vec<Value>, String> {
    let mut cases = previous(c, attempt)?;
    if !report["witness"].is_null() || !report["concrete_replay"].is_null() {
        cases.push(json!({"run":attempt.run(), "candidate":c.revisions.step,
            "first":report["first"],"first_replay":report["first_replay"],"solver":report["witness"],"concrete_replay":report["concrete_replay"]}));
    }
    Ok(cases)
}

fn decision(args: &CheckArgs, v: &Verdict) -> Value {
    if let Some(reason) = &args.retain_reason {
        return json!({"action":"retain", "reason":reason});
    }
    if v.result == REFUSED {
        return json!({"action":"repair", "reason":"The edit was refused."});
    }
    if v.size.tokens[1] >= v.size.tokens[0] && v.size.nodes[1] >= v.size.nodes[0] {
        return json!({"action":"retain","reason":"Neither syntax tree leaves nor named syntax nodes decreased across the scope."});
    }
    json!({"action":"review", "reason":"Check structural benefit and remaining evidence before adoption."})
}

fn command(c: &Context, args: &CheckArgs) -> Value {
    let mut argv = json!([
        "lesscode-core",
        "step",
        "check",
        "--repo",
        args.repo,
        "--declaration",
        c.path,
        "--work",
        args.work
    ]);
    if let Some(count) = args.workers {
        argv.as_array_mut()
            .unwrap()
            .extend([json!("--workers"), json!(count.to_string())]);
    }
    argv
}

pub(super) fn build(
    c: &Context,
    args: &CheckArgs,
    attempt: &Attempt,
    v: &Verdict,
    report: &Value,
) -> Result<Value, String> {
    let measured = costs(c, v).unwrap_or_else(|why| {
        json!({"unavailable":why,
        "scope":{"tokens":change(v.size.tokens),"nodes":change(v.size.nodes)}})
    });
    let witnesses = history(c, attempt, report)?;
    let pending = v
        .checks
        .iter()
        .filter(|check| check.result == super::super::verdict::NOT_JUDGED)
        .map(|check| check.name)
        .collect::<Vec<_>>();
    let original = c.hashes_of(&c.base_tree);
    let guidance=witnesses.last().filter(|w|w["run"]==attempt.run()).map(|_| {
        format!("Restore original sources, commit tests alone, then run step plan with --protect-refusal {} in a fresh work directory. Keep the full domain.",attempt.run())
    });
    let replay = json!({"checkout":c.declaration.branch,"required_revision":v.revision,"argv":command(c,args)});
    Ok(json!({
        "run":attempt.run(), "base":v.base, "candidate":v.revision, "plan_sha256":attempt.plan(),
        "declaration":v.hashes.declaration, "original_tests":original.tests, "candidate_tests":v.hashes.tests,
        "domain":report["domain"],"coverage_gaps":report["coverage_gaps"],"solver_status":report["status"],
        "prior_refusal":attempt.prior(), "witnesses":witnesses, "protection":report["protection"],
        "cost":measured, "decision":decision(args,v), "result":v.result, "pending":pending,
        "replay":replay,"repair":guidance
    }))
}
