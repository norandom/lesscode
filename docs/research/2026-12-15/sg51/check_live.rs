// Recheck the sealed bytes on both entry points, including earlier calls.
fn check_live(state: &Value, args: &[String]) -> Check<()> {
    require(
        args[2] == "/trial/live/active.json" && args[3] == "/trial/current.json",
        "selection path",
    )?;
    require(state["exit"] == 0, "failed check")?;
    let captures = state["captures"].as_object().ok_or("captures")?;
    for (name, hash) in captures {
        let bytes = regular(Path::new(name)).map_err(|_| "missing capture")?;
        require(digest(&bytes)? == *hash, "changed capture")?;
    }
    Ok(())
}
