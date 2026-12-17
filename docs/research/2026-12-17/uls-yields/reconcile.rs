// Exits for this caller: BadSignature retries, success returns, no other exceptions admitted.
fn enclosing(load: &V) -> Result<(), &'static str> {
    let calls = load["calls"].as_array().ok_or("missing calls")?;
    let failed = calls.iter().any(|c| c["exit"] == "BadSignature");
    if failed != (load["exception"] == "BadSignature")
        || (!failed && !load["exception"].is_null())
        || calls.last().is_none_or(|c| c["exit"] != load["exit"]) {
        return Err("enclosing exit");
    }
    Ok(())
}

fn reconcile(input: &V, row: &V, load: &V, calls: &[V], slots: &[V]) -> Result<(), &'static str> {
    enclosing(load)?;
    let source = &input["producer"];
    let stream = source["operations"].as_array().ok_or("missing producer")?;
    if source["attempt"] != input["attempt"] || source["node"] != input["node"]
        || source["worker"] != row["worker"] || source["worker"].as_str().is_none() {
        return Err("producer identity");
    }
    if stream.len() != row["loads"].as_array().unwrap().len() {
        return Err("operation count");
    }
    let op = stream.last().ok_or("missing operation")?;
    if op["keys"] != 1 || slots.len() > 2 || op["fallback_count"] != slots.len() - 1 {
        return Err("configuration bounds");
    }
    let events = op["yields"].as_array().ok_or("missing yields")?;
    if events.len() != calls.len() {
        return Err("yield count");
    }
    for (i, (event, call)) in events.iter().zip(calls).enumerate() {
        if event["instruction"] != "YIELD_VALUE" || event["caller"] != 339
            || event["line"] != [297, 309][i] {
            return Err("yield site");
        }
        for field in ["receiver", "digest", "derivation"] {
            if !event[field].is_string() || event[field] != call[field] {
                return Err("yield settings");
            }
        }
    }
    if op["returned"] != (load["exit"] == "returned") {
        return Err("operation outcome");
    }
    Ok(())
}
