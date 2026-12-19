//! These readers never invoke a project command. They resolve a fixed pair
//! of names using the supplied working-tree or committed-object reader.
use super::super::{Expected, Status, Verified};
use super::*;

pub(in crate::step::attempt) fn partial(expected: Expected) -> R<Verified> {
    let h = expected.handoff.as_ref().ok_or("interrupted check")?;
    Ok(Verified {
        manifest_sha256: h["manifest"]
            .as_str()
            .ok_or("missing selected manifest")?
            .to_owned(),
        verdict_sha256: h["verdict"]
            .as_str()
            .ok_or("missing selected verdict")?
            .to_owned(),
        expected,
    })
}

fn report(doc: &Value, publication: &str) -> Value {
    json!({"status":"no-model","handoff":repair::handoff(doc),"bounds":doc["plan"]["contract"],
        "run":doc["run"],"plan_sha256":doc["plan_sha256"],"manifest_sha256":digest(doc),
        "publication":publication,"open":doc["open"],"first":doc["first"]})
}

pub(super) fn persist(c: &Context, a: &Attempt, v: &mut Verdict, mut doc: Value) -> R<()> {
    let outputs = &c.declaration.outputs;
    if v.result == ACCEPTED {
        let checked = select(c, a.prior()).and_then(|s| {
            if s.plan != doc["plan"] {
                return Err("selection changed during check".into());
            }
            receipt::complete(c, &s, &doc)
        });
        if let Err(reason) = checked {
            doc["open"].as_array_mut().unwrap().push(json!(reason));
            v.not_judged("publication", reason);
        }
    }
    doc["invocation"] = receipt::invocation(&doc);
    let complete = v.result == ACCEPTED;
    if complete {
        v.pass("publication", "verified selected observation");
    }
    v.comparison = Some(report(&doc, if complete { "verified" } else { "withheld" }));
    let bytes = serde_json::to_vec_pretty(v).map_err(|e| e.to_string())?;
    evidence::put(
        &c.repo,
        &outputs.evidence,
        doc.to_string().as_bytes(),
        false,
    )?;
    evidence::put(&c.repo, &outputs.verdict, &bytes, false)?;
    let mut handoff = repair::handoff(&doc);
    handoff["verdict"] = json!(sha(&bytes));
    let proof = complete.then(|| Verified {
        expected: a.expected.clone(),
        manifest_sha256: digest(&doc),
        verdict_sha256: sha(&bytes),
    });
    a.finish(v.result, &v.reasons, proof, Some(handoff))
}

pub(in crate::step::attempt) fn validate(
    c: &Context,
    proof: &Verified,
    mut read: impl FnMut(&str) -> R<Vec<u8>>,
) -> R<Value> {
    let out = &c.declaration.outputs;
    let data = read(&out.evidence)?;
    let decision = read(&out.verdict)?;
    if sha(&data) != proof.manifest_sha256 || sha(&decision) != proof.verdict_sha256 {
        return Err("unselected observation or verdict bytes".into());
    }
    let doc = evidence::json(&data)?;
    let v = evidence::json(&decision)?;
    let expected = &proof.expected;
    if doc["receipt"] != "ordered-check-v1"
        || doc["run"] != expected.run
        || doc.to_string().as_bytes() != data
        || !doc["open"].is_array()
        || doc["invocation"] != receipt::invocation(&doc)
    {
        return Err("unknown, mixed or inconsistent invocation".into());
    }
    let prior = expected.prior_refusal.as_deref();
    if repair::latest(c, None)?.as_deref() != prior {
        return Err("refusal selection changed".into());
    }
    let s = select(c, prior)?;
    if s.plan != doc["plan"]
        || expected.plan_sha256.as_deref() != Some(&digest(&s.plan))
        || doc["plan_sha256"] != digest(&s.plan)
    {
        return Err("different selected plan".into());
    }
    decision_valid(c, &v, &doc)?;
    if !matches!(expected.status, Status::Complete { .. }) || v["reasons"] != json!([]) {
        return Err("incomplete selection".into());
    }
    receipt::complete(c, &s, &doc)?;
    Ok(v)
}

fn decision_valid(c: &Context, v: &Value, doc: &Value) -> R<()> {
    let complete = doc["invocation"]["status"] == "complete";
    if v["receipt"] != "step-verdict-v1"
        || v["base"] != c.revisions.base
        || v["revision"] != c.revisions.step
        || v["hashes"] != json!(c.hashes_of(&c.step_tree))
        || v["step"] != c.declaration.step
        || v["spec"] != c.declaration.spec
        || v["result"] != if complete { ACCEPTED } else { NOT_JUDGED }
        || v["comparison"] != report(doc, if complete { "verified" } else { "withheld" })
    {
        return Err("wrong observed decision".into());
    }
    if !complete {
        return Err("partial observation has open obligations".into());
    }
    if v["checks"]
        .as_array()
        .is_none_or(|rows| rows.is_empty() || rows.iter().any(|r| r["result"] != "pass"))
    {
        return Err("unmet verdict checks".into());
    }
    Ok(())
}
