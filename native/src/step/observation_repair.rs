//! Keep the original refusal across attempts, including an unsuccessful repair.
//! Only private records made by this writer can name a refused candidate.
use super::*;
use crate::step::{revisions, trees};

pub(super) fn latest(c: &Context, requested: Option<&str>) -> R<Option<String>> {
    let path = super::super::directory(&c.repo, &c.path)?.join("last-refusal");
    let last = super::super::read_optional(&path)
        .map_err(io)?
        .map(String::from_utf8)
        .transpose()
        .map_err(|e| e.to_string())?;
    if requested.is_some() && requested != last.as_deref() {
        return Err("wrong refusal predecessor".into());
    }
    Ok(last)
}

pub(super) fn history(c: &Context, s: &Selection, prior: Option<&str>) -> R<Vec<Value>> {
    let Some(id) = prior else { return Ok(vec![]) };
    let previous = Attempt::refusal(c, id)?;
    let records = previous["witnesses"]
        .as_array()
        .ok_or("missing refused observations")?;
    if records.last().is_none_or(|x| x["run"] != id) {
        return Err("mismatched refusal predecessor".into());
    }
    let mut parent = c.revisions.base.as_str();
    for row in records {
        let revision = row["candidate"].as_str().ok_or("missing fault")?;
        if revisions::resolve(&c.repo, revision)? != revision
            || !revisions::is_ancestor(&c.repo, parent, revision)?
            || row["base"] != c.revisions.base
            || row["contract"] != digest(&s.plan["contract"])
        {
            return Err("unrelated refusal".into());
        }
        let tree = trees::tree(&c.repo, revision)?;
        let file = tree
            .get(&s.contract.source)
            .ok_or("missing refused source")?;
        if row["source"] != sha(&revisions::blob(&c.repo, file)?) {
            return Err("wrong refused source".into());
        }
        parent = revision;
    }
    if !revisions::is_ancestor(&c.repo, parent, &c.revisions.step)? {
        return Err("fault outside repair history".into());
    }
    Ok(records.clone())
}

pub(super) fn handoff(doc: &Value) -> Value {
    let plan = &doc["plan"];
    let mut records = plan["witnesses"].as_array().cloned().unwrap_or_default();
    if let Some(first) = doc["first"].as_u64() {
        let c = &plan["contract"];
        let states = &doc["observations"]["step"]["calls"][0]["states"];
        records.push(json!({"base":plan["base"],"candidate":plan["candidate"],"run":doc["run"],
            "contract":digest(c),"source":plan["step_source"],"test":plan["test"],
            "input":c["input"],"initial":c["initial"],"reference":c["states"],
            "observed":states,"first":first,"prior":if first==0{&c["initial"]}else{&states[first as usize-1]}}));
    }
    json!({"witnesses":records,"protection":plan["prior_refusal"],"manifest":digest(doc)})
}

pub(super) fn control(
    c: &Context,
    s: &Selection,
    local: &CheckArgs,
    a: &Attempt,
    doc: &mut Value,
) -> R<()> {
    let cases = s.plan["witnesses"].as_array().ok_or("missing history")?;
    if cases.is_empty() {
        if s.plan["original_test"] != s.plan["test"] {
            return Err("test change without a selected refusal".into());
        }
        return Ok(());
    }
    if s.plan["test"] == s.plan["original_test"] {
        return Err("protect the refused input with the reviewed regression and replan".into());
    }
    for (index, case) in cases.iter().enumerate() {
        let side = case["run"].as_str().ok_or("missing refusal ID")?;
        let replay = arm::observe(c, s, local, a.run(), side, &format!("fault-{index}"));
        doc["controls"][side] = replay;
        validate(s, a.run(), case, &doc["controls"][side])?;
    }
    Ok(())
}

pub(super) fn validate(s: &Selection, id: &str, case: &Value, row: &Value) -> R<()> {
    let side = case["run"].as_str().ok_or("missing fault ID")?;
    let ticket = format!("{id}-{side}");
    let calls: Vec<Invocation> = serde_json::from_value(row["calls"].clone())
        .map_err(|e| format!("no observed regression: {e}, gaps: {}", row["open"]))?;
    if calls.len() != 2
        || calls[0].exit != 1
        || row["ticket"] != ticket
        || row["calls"][0]["states"] != case["observed"]
        || row["difference"] != case["first"]
        || json!(arm::compare(s, side, &ticket, row, &calls)?) != case["first"]
    {
        return Err("regression did not reproduce the refused difference".into());
    }
    Ok(())
}

pub(super) fn fault<'a>(s: &'a Selection, side: &str) -> R<&'a Value> {
    s.plan["witnesses"]
        .as_array()
        .and_then(|a| a.iter().find(|r| r["run"] == side))
        .ok_or_else(|| "unknown refused arm".into())
}
