// SG49 has a native verdict and external captures instead of a bound verdict.
fn verified(bundle: &Bundle, state: &Value) -> Check<Value> {
    for (name, bytes) in bundle {
        if state["files"][name] != digest(bytes)? {
            return Err(format!("changed {name}").into());
        }
    }
    let raw = &bundle["verdict.json"];
    require(state["verdict"] == digest(raw)?, "verdict")?;
    let verdict: Value = serde_json::from_slice(raw)?;
    require(
        verdict["result"] == "accepted"
            && verdict["revision"] == state["revision"]
            && verdict["base"] == state["base"],
        "decision",
    )?;
    Ok(verdict)
}
