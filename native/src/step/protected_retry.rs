//! A protected plan starts at a tests-only commit on the original code.
//! The refused commit remains the fault control. It is never the new base.
use super::*;
use crate::step::attempt::Attempt;
use crate::step::revisions::resolve;
use crate::step::trees::{changed_paths, pin_copy, tree};

pub(super) fn with_tests(c: &Context, mut base: Files, pin: &Files) -> Files {
    for (name, entry) in pin {
        if c.declaration.is_test_path(name) {
            base.insert(name.clone(), entry.clone());
        }
    }
    base
}

fn describe(c: &Context, commit: &str, id: &str) -> Result<Value, String> {
    let refused = Attempt::refusal(c, id)?;
    let parent = resolve(&c.repo, &format!("{commit}^"))?;
    let previous = tree(&c.repo, &parent)?;
    let pinned = tree(&c.repo, commit)?;
    let changes = changed_paths(&previous, &pinned);
    let protected = c.hashes_of(&pinned);
    let original = c.hashes_of(&c.base_tree);
    if changes.is_empty()
        || changes.iter().any(|f| !c.declaration.is_test_path(f))
        || protected.tests == original.tests
        || protected.scope != original.scope
    {
        return Err("protection needs a tests-only commit on the original source".into());
    }
    if refused["base"] != c.revisions.base
        || refused["declaration"] != protected.declaration
        || refused["original_tests"] != original.tests
        || refused["candidate_tests"] != c.hashes_of(&previous).tests
    {
        return Err("refusal does not match the reference, declaration or prior tests".into());
    }
    let evidence = refused["witnesses"]
        .as_array()
        .and_then(|cases| cases.last())
        .filter(|case| case["run"] == id && case["candidate"] == refused["candidate"])
        .ok_or("refusal has no confirmed witness")?;
    Ok(json!({
        "refusal":id, "candidate":refused["candidate"], "pin":commit,
        "original_tests":original.tests, "protected_tests":protected.tests,
        "prior_tests":refused["candidate_tests"], "witness":evidence,
        "prior_plan_sha256":refused["plan_sha256"]
    }))
}

pub(super) fn prepare(c: &Context, args: &PlanArgs) -> Result<Option<Value>, String> {
    args.protect_refusal
        .as_deref()
        .map(|id| describe(c, &c.revisions.step, id))
        .transpose()
}

fn reject_fault(c: &Context, work: &Path, fault: &str) -> Result<Value, String> {
    let d = &c.declaration;
    let copy = work.join("pin-control");
    let copied = pin_copy(
        &c.repo,
        fault,
        &c.revisions.step,
        |path| d.is_test_path(path),
        &copy,
    )?;
    if !copied.skipped.is_empty() {
        return Err("non-regular pin control input".into());
    }
    let result = crate::step::check_runs::pin_control(c, &copy)?;
    let output = result.output;
    if result.exit_code != Some(100)
        || result.timed_out
        || !output.contains("Summary [")
        || !output.contains("failed")
        || output.contains("could not compile")
    {
        return Err(format!(
            "protected test did not reject the refused revision: {output}"
        ));
    }
    Ok(json!({"command":d.test, "exit":result.exit_code, "output":output}))
}

#[cfg(all(target_os = "linux", target_arch = "x86_64"))]
fn replay(c: &Context, identity: &Value, proposal: Option<&str>) -> Result<Value, String> {
    let fault = identity["candidate"]
        .as_str()
        .ok_or("missing refused revision")?;
    let witness = &identity["witness"];
    let difference = witness["solver"]
        .get("difference")
        .unwrap_or(&witness["first"]);
    crate::step::comparison::reproduce(&c.repo, &c.revisions.base, fault, difference, proposal)
}

#[cfg(not(all(target_os = "linux", target_arch = "x86_64")))]
fn replay(_: &Context, _: &Value, _: Option<&str>) -> Result<Value, String> {
    Err("protected trials require Linux x64".into())
}

pub(super) fn prove(
    c: &Context,
    work: &Path,
    identity: Value,
    proposal: Option<&str>,
) -> Result<Value, String> {
    let candidate = identity["candidate"]
        .as_str()
        .ok_or("missing refused revision")?;
    let witness = replay(c, &identity, proposal)?;
    let control = reject_fault(c, work, candidate)?;
    let proof = json!({"identity":identity,"replay":witness,"control":control});
    let bytes = encoded(&proof)?;
    fs::write(work.join("pin.json"), &bytes).map_err(|e| e.to_string())?;
    Ok(json!({"identity":identity, "replay":witness, "pin_sha256":sha256_hex_bytes(&bytes)}))
}

pub(super) fn verify(c: &Context, work: &Path, commit: &str, saved: &Value) -> Result<(), String> {
    let id = saved["identity"]["refusal"]
        .as_str()
        .ok_or("missing protected refusal")?;
    let identity = describe(c, commit, id)?;
    let bytes = fs::read(work.join("pin.json")).map_err(|e| format!("missing pin receipt: {e}"))?;
    let proof: Value = serde_json::from_slice(&bytes).map_err(|e| e.to_string())?;
    if saved["identity"] != identity
        || proof["identity"] != identity
        || proof["replay"] != saved["replay"]
        || saved["pin_sha256"] != sha256_hex_bytes(&bytes)
        || proof["control"]["exit"] != 100
    {
        return Err("protected plan or pin evidence changed".into());
    }
    Ok(())
}
