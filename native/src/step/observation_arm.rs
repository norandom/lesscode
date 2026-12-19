use super::*;
use crate::adapters::ordered;

use crate::step::{
    observed_run::{self, Capture},
    trees,
};
use std::path::Path;

pub(super) fn tools(c: &Context, s: &Selection) -> R<()> {
    for (name, expected) in &s.review.tools {
        let file = c.repo.join(name);
        if sha(&fs::read(file).map_err(|e| format!("{name}: {e}"))?) != *expected {
            return Err(format!("changed observation tool {name}"));
        }
    }
    Ok(())
}

pub(super) fn observe(
    c: &Context,
    s: &Selection,
    local: &CheckArgs,
    run: &str,
    side: &str,
    directory: &str,
) -> Value {
    let ticket = format!("{run}-{side}");
    let mut result = json!({"ticket":ticket,"open":[]});
    if let Err(reason) = collect(c, s, local, side, directory, &ticket, &mut result) {
        result["open"].as_array_mut().unwrap().push(json!(reason));
    }
    result
}

fn collect(
    c: &Context,
    s: &Selection,
    local: &CheckArgs,
    side: &str,
    directory: &str,
    ticket: &str,
    out: &mut Value,
) -> R<()> {
    tools(c, s)?;
    // The parent already identifies this attempt. Keep the two full IDs
    // in the worker protocol, outside the path used to launch processes.
    let root = local.work.canonicalize().map_err(io)?.join(directory);
    fs::create_dir(&root).map_err(io)?;
    let src = root.join("src");
    isolate(c, s, side, &src)?;
    let d = &c.declaration;
    let mut config = d.run_config_json(&src, &d.focus)?;
    observed_run::bind(&mut config, &src, &d.language, &d.scope)?;
    config["env"]["LESSCODE_ATTEMPT"] = json!(ticket);
    config["env"]["LESSCODE_EVENTS"] = json!(root.join("events.jsonl"));
    config["env"]["LESSCODE_INPUT"] = json!(s.contract.input.to_string());
    let cap = observed_run::capture(&config, &root.join("mutation"), vec![s.contract.mutation])?;
    out["artifact"] = json!(cap.artifact());
    out["receipt_sha256"] = json!(cap.digest());
    out["snapshot"] = config["expect_snapshot"].clone();
    out["open"] = json!(cap.open_kills());
    if !matches!(cap.outcome, Ok(0)) {
        out["open"]
            .as_array_mut()
            .unwrap()
            .push(json!(format!("driver: {:?}", cap.outcome)));
    }
    tools(c, s)?;
    let calls = events(&root)?;
    out["calls"] = json!(calls);
    out["difference"] = json!(compare(s, side, ticket, out, &calls)?);
    Ok(())
}

fn events(root: &Path) -> R<Vec<Invocation>> {
    if fs::metadata(root.join("events.jsonl")).map_err(io)?.len() > 4 * 1024 * 1024 {
        return Err("worker report exceeds 4 MiB".into());
    }
    let bytes = evidence::disk(root, "events.jsonl")?;
    let text = std::str::from_utf8(&bytes).map_err(|e| e.to_string())?;
    text.lines()
        .map(|line| serde_json::from_str(line).map_err(|e| format!("worker: {e}")))
        .collect()
}

pub(super) fn compare(
    s: &Selection,
    side: &str,
    ticket: &str,
    out: &Value,
    calls: &[Invocation],
) -> R<Option<usize>> {
    let receipt = Capture::read(
        out["artifact"]
            .as_str()
            .ok_or("missing artifact")?
            .as_bytes(),
        out["receipt_sha256"].as_str().ok_or("missing digest")?,
    )?;
    if receipt["review"]["snapshot"] != out["snapshot"] || receipt["pack_sha256"] != s.plan["pack"]
    {
        return Err("changed snapshot or pack".into());
    }
    ordered::Selection {
        contract: &s.contract,
        attempt: ticket,
        source_hash: if matches!(side, "base" | "step") {
            &s.plan[format!("{side}_source")]
        } else {
            &repair::fault(s, side)?["source"]
        }
        .as_str()
        .ok_or("missing source")?,
        test_hash: s.plan["test"].as_str().ok_or("missing test")?,
    }
    .compare(&receipt, calls)
}

fn isolate(c: &Context, s: &Selection, side: &str, src: &Path) -> R<()> {
    let r = &c.revisions;
    if side == "base" {
        trees::pin_copy(&c.repo, &r.base, &r.step, |p| p == s.contract.test, src)?;
    } else if side == "step" {
        trees::fresh_copy(&c.repo, &r.step, src)?;
    } else {
        let refused = repair::fault(s, side)?["candidate"]
            .as_str()
            .ok_or("missing refused candidate")?;
        trees::pin_copy(&c.repo, refused, &r.step, |p| p == s.contract.test, src)?;
    }
    Ok(())
}
