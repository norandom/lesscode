//! Canonical invocation references. Mutation reports remain opaque UTF-8 bytes
//! until their original digest has been checked, including fractional durations.
use super::*;
use crate::scope::discovery::inventory::selection::scope_digest;
use crate::step::observed_run::{unmet, Capture};

fn reference(call: &Value, root: &str, key: &str) -> Value {
    json!({"pointer":format!("{root}/{key}"),"sha256":digest(&call[key])})
}

fn links(side: &str, row: &Value) -> Value {
    let root = format!("/observations/{side}");
    let calls = row["calls"]
        .as_array()
        .into_iter()
        .flatten()
        .enumerate()
        .map(|(i, call)| {
            let path = format!("{root}/calls/{i}");
            json!({"loaded":reference(call,&path,"loaded"),"effects":reference(call,&path,"states"),
            "test":reference(call,&path,"test"),"worker":call["worker"]})
        })
        .collect::<Vec<_>>();
    json!({"ticket":row["ticket"],"snapshot":row["snapshot"],"calls":calls,
        "artifact":format!("{root}/artifact"),"receipt_sha256":row["receipt_sha256"]})
}

pub(super) fn invocation(doc: &Value) -> Value {
    let obs = &doc["observations"];
    let mut open = doc["open"].clone();
    if let Some(i) = doc.get("first") {
        open.as_array_mut().unwrap().push(json!({"difference":i}));
    }
    if let Some(changes) = doc["boundary"].get("differences") {
        open.as_array_mut()
            .unwrap()
            .push(json!({"boundary":changes}));
    }
    let status = if open == json!([]) {
        "complete"
    } else {
        "partial"
    };
    let mut result = json!({"schema":"uls-shared-v2","run":doc["run"],"language":doc["plan"]["language"],
        "plan_sha256":doc["plan_sha256"],"status":status,"open":open,
        "sides":{"base":links("base",&obs["base"]),"step":links("step",&obs["step"])}});
    if let Some(data) = doc.get("boundary") {
        result["boundary"] = json!({"pointer":"/boundary","sha256":digest(data)});
    }
    result
}

// The driver stores raw hashes for files with selected mutation sites.
// The reviewed scope includes the other files too. They remain bound by
// the pinned Git trees, the isolated inventory and the full scope digest.
fn mutation_files(c: &Context, s: &Selection, receipt: &Value, source: &Value) -> R<()> {
    let hashes = receipt["source_files_sha256"]
        .as_object()
        .ok_or("missing mutation sources")?;
    let planned = receipt["review"]["planned"]
        .as_array()
        .ok_or("missing mutations")?;
    for (name, hash) in hashes {
        if !c.declaration.scope.contains(name) {
            return Err("unexpected mutation source".into());
        }
        let expected = if name == &s.contract.source {
            source.clone()
        } else {
            json!(sha(c.text(&c.base_tree, name)?.as_bytes()))
        };
        if hash != &expected {
            return Err("mutation source differs from Git".into());
        }
    }
    for job in planned {
        let file = job["site"]["file"]
            .as_str()
            .ok_or("missing mutation file")?;
        if !hashes.contains_key(file) {
            return Err("missing mutation source identity".into());
        }
    }
    if hashes.get(&s.contract.source) != Some(source) {
        return Err("unidentified primary source".into());
    }
    Ok(())
}

fn inputs(c: &Context, s: &Selection, receipt: &Value, source: &Value, test: &Value) -> R<()> {
    let d = &c.declaration;
    let review = &receipt["review"];
    let snapshot = review["snapshot"].as_str().ok_or("missing snapshot")?;
    let scope = scope_digest(snapshot, &d.language, &d.scope.iter().cloned().collect());
    let command = sha(&serde_json::to_vec(&d.test).map_err(|e| e.to_string())?);
    let tests = sha(format!(
        "{}\t{}",
        s.contract.test,
        test.as_str().ok_or("missing test")?
    )
    .as_bytes());
    mutation_files(c, s, receipt, source)?;
    if receipt["receipt"] != "deconvolution-run-v1"
        || receipt["language"] != d.language
        || receipt["pack_sha256"] != s.plan["pack"]
        || receipt["test_files_sha256"] != tests
        || review["source_files"] != json!(d.scope)
        || review["scope_sha256"] != scope
        || review["test_paths"] != json!(d.test_paths)
        || review["test_command_sha256"] != command
    {
        return Err("unbound source, scope, pack or test inputs".into());
    }
    Ok(())
}

pub(super) fn complete(c: &Context, s: &Selection, doc: &Value) -> R<()> {
    let id = doc["run"].as_str().ok_or("missing run")?;
    for side in ["base", "step"] {
        let row = &doc["observations"][side];
        let ticket = format!("{id}-{side}");
        let receipt = Capture::read(
            row["artifact"]
                .as_str()
                .ok_or("missing mutation report")?
                .as_bytes(),
            row["receipt_sha256"].as_str().ok_or("missing digest")?,
        )?;
        let source = &s.plan[format!("{side}_source")];
        inputs(c, s, &receipt, source, &s.plan["test"])?;
        let calls: Vec<Invocation> =
            serde_json::from_value(row["calls"].clone()).map_err(|e| e.to_string())?;
        if row["ticket"] != ticket
            || row["open"] != json!([])
            || row.get("difference") != Some(&Value::Null)
            || !unmet(&receipt)?.is_empty()
            || receipt["review"]["functions"] != json!(c.declaration.focus)
            || arm::compare(s, side, &ticket, row, &calls)?.is_some()
        {
            return Err("incomplete or inconsistent worker observation".into());
        }
        let name = format!("{side}-run.json");
        let raw = doc["ordinary"][name]
            .as_str()
            .ok_or("missing ordinary run")?;
        let run = evidence::json(raw.as_bytes())?;
        inputs(c, s, &run, source, &s.plan["test"])?;
        if !run["void"].is_null()
            || run["incomplete"] != false
            || run["review"]["unexecuted"] != json!([])
        {
            return Err("incomplete ordinary checks".into());
        }
    }
    components::complete(s, doc)?;
    controls(s, doc, id)?;
    criteria(c, &doc["ordinary"])
}

fn controls(s: &Selection, doc: &Value, id: &str) -> R<()> {
    let history = s.plan["witnesses"].as_array().ok_or("missing witnesses")?;
    if history.is_empty() != (s.plan["test"] == s.plan["original_test"])
        || doc["controls"].as_object().map_or(0, |m| m.len()) != history.len()
    {
        return Err("unprotected repair".into());
    }
    for case in history {
        let name = case["run"].as_str().ok_or("missing refusal")?;
        repair::validate(s, id, case, &doc["controls"][name])?;
    }
    Ok(())
}

fn criteria(c: &Context, files: &Value) -> R<()> {
    let expected = &c.declaration.criteria;
    if files.as_object().map_or(0, |m| m.len()) != 2 + usize::from(!expected.is_empty()) {
        return Err("unexpected ordinary reports".into());
    }
    if expected.is_empty() {
        return Ok(());
    }
    let raw = files["criteria.json"]
        .as_str()
        .ok_or("missing criterion report")?;
    let v = evidence::json(raw.as_bytes())?;
    let rows = v["criteria"].as_array().ok_or("missing criteria")?;
    if v["revision"] != c.revisions.step
        || rows.len() != expected.len()
        || rows.iter().zip(expected).any(|(r, t)| {
            r["passed"] != true
                || r["exit_code"] != 0
                || r["id"] != t.id
                || r["command"] != json!(t.command)
        })
    {
        return Err("invalid criteria".into());
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn canonical_references_match_frozen_vectors() {
        let fixture = include_bytes!("../../adapters/fixtures/ordered-digests.json");
        let vectors: Vec<(String, String, String)> = serde_json::from_slice(fixture).unwrap();
        assert_eq!(vectors.len(), 89);
        for (name, hex, expected) in vectors {
            let bytes = (0..hex.len())
                .step_by(2)
                .map(|i| u8::from_str_radix(&hex[i..i + 2], 16).unwrap())
                .collect::<Vec<_>>();
            let got = evidence::json(&bytes)
                .ok()
                .filter(crate::adapters::ordered::exact)
                .filter(|v| v.to_string().as_bytes() == bytes)
                .as_ref()
                .map(digest);
            assert_eq!(got.as_deref().unwrap_or("refuse"), expected, "{name}");
        }
    }
}
