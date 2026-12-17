use serde_json::{json, Value as V};
use std::io;

// One reviewed operation per packet. The controller supplies an independent test outcome.
fn evidence<'a>(input: &V, row: &'a V) -> Result<&'a V, &'static str> {
    if !row.is_object() {
        return Err("missing worker");
    }
    if row["attempt"] != input["attempt"] || row["node"] != input["node"] {
        return Err("wrong attempt");
    }
    let loads = row["loads"].as_array().ok_or("missing loads")?;
    let load = loads.last().ok_or("missing operation")?;
    let slots = load["configured"].as_array().ok_or("missing choices")?;
    if input["choices"].is_array() && input["choices"] != load["configured"] {
        return Err("changed configuration");
    }
    let calls = load["calls"].as_array().ok_or("missing calls")?;
    if calls.is_empty() || calls.len() > slots.len() {
        return Err("invalid count");
    }
    for (i, call) in calls.iter().enumerate() {
        if call["span"] != input["span"] || !input["names"].as_array()
            .is_some_and(|defs| defs.contains(&call["method"])) {
            return Err("unmatched source");
        }
        if call["instance"] != i || call["receiver"] != slots[i] {
            return Err("receiver sequence");
        }
        if !call["digest"].is_string() || !call["derivation"].is_string() {
            return Err("missing settings");
        }
        if call["exit"] != "returned" && call["exit"] != "BadSignature" {
            return Err("unknown exit");
        }
        if call["exit"] == "returned" && i + 1 < calls.len() {
            return Err("continued after success");
        }
    }
    if calls.last().unwrap()["exit"] == "BadSignature" && calls.len() < slots.len() {
        return Err("missing fallback");
    }
    if input["stream"] == true && (!load["cursor"].is_u64() || load["end"] != load["cursor"]) {
        return Err("cursor evidence");
    }
    Ok(load)
}

fn decide(input: &V) -> V {
    let mut result = json!({"test":input["test"],"node":input["node"],"complete":false,
        "use":input["use"],"names":input["names"],"affects":["signer selection","return or error"]});
    match evidence(input, &input["worker"]) {
        Err(reason) => result["gap"] = json!(reason),
        Ok(load) => {
            result["observation"] = load.clone();
            result["unused"] = json!(&load["configured"].as_array().unwrap()
                [load["calls"].as_array().unwrap().len()..]);
            result["decision"] = if input["stream"] != true {
                json!("observed dispatch")
            } else if !input["reference"].is_u64() {
                json!("missing reference")
            } else if input["reference"] != load["cursor"] {
                json!("refuse cursor difference")
            } else {
                json!("sample only")
            };
        }
    }
    result
}

fn main() -> Result<(), serde_json::Error> {
    let inputs: Vec<V> = serde_json::from_reader(io::stdin())?;
    println!("{}", json!(inputs.iter().map(decide).collect::<Vec<_>>()));
    Ok(())
}
