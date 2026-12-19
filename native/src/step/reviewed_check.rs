//! Combine evidence without turning an unavailable solver into acceptance
//! or erasing an earlier refusal. Only reviewed steps come through here.
use super::attempt::Attempt;
use super::check::CheckArgs;
use super::context::Context;
use super::obligation;
use super::verdict::{Verdict, ACCEPTED, REFUSED};
use serde_json::{json, Value};
use std::fs;
use std::path::Path;

#[path = "repair_handoff.rs"]
mod handoff;

pub(super) fn judge(
    c: &Context,
    args: &CheckArgs,
    attempt: &Attempt,
    verdict: &mut Verdict,
    ordinary: impl FnOnce(&CheckArgs, &mut Verdict) -> Result<(), String>,
) -> Result<(), String> {
    super::attempt::evidence::outputs(c)?;
    predecessor(c)?;
    let outputs = &c.declaration.outputs;
    for name in [&outputs.verdict, &outputs.evidence, &outputs.ledger] {
        super::attempt::evidence::plain(&c.repo, name)?;
    }
    let mut local = args.clone();
    let attempts = args.work.join("attempts");
    fs::create_dir_all(&attempts).map_err(|e| e.to_string())?;
    local.work = attempts.join(attempt.run());
    fs::create_dir(&local.work).map_err(|e| e.to_string())?;
    if super::review_anchor::required() {
        return super::attempt::concrete::judge(c, args, &local, attempt, verdict, ordinary);
    }
    let mut report = json!({
        "run":attempt.run(), "plan_sha256":attempt.plan(), "prior_refusal":attempt.prior(),
        "status":"pending", "publication":"pending",
        "domain":crate::adapters::trial_thresholds::domain()
    });
    let planned =
        obligation::verify(c, &args.work, args.workers, attempt.plan()).and_then(|plan| {
            handoff::require_pin(c, attempt, &plan.protection)?;
            Ok(plan)
        });
    if let Ok(plan) = &planned {
        report["protection"] = plan.protection.clone();
    }
    if verdict.result == ACCEPTED {
        if let Err(reason) = ordinary(&local, verdict) {
            verdict.not_judged("tests and fault runs", reason);
        }
    }
    let previous = verdict.result;
    let result = compare(
        c,
        &local.work,
        verdict,
        planned.map(|plan| plan.solver),
        &mut report,
    )
    .and_then(|_| current(c, args, attempt));
    if result.is_err() && report["status"] == "bounded_unsat" {
        report["status"] = json!("inconclusive");
    }
    finish(verdict, &mut report, previous, result);
    publish(c, args, attempt, verdict, report)
}

fn publish(
    c: &Context,
    args: &CheckArgs,
    attempt: &Attempt,
    verdict: &mut Verdict,
    mut report: Value,
) -> Result<(), String> {
    let mut verified = None;
    if verdict.result == ACCEPTED {
        match attempt.publish(c, &args.work, verdict, &report) {
            Ok(digest) => {
                report["publication"] = json!("verified");
                report["manifest_sha256"] = json!(digest.manifest_sha256);
                verdict.pass("publication", "verified immutable evidence");
                verified = Some(digest);
            }
            Err(reason) => verdict.not_judged("publication", reason),
        }
    }
    let handoff = handoff::build(c, args, attempt, verdict, &report)?;
    report["handoff"] = handoff.clone();
    verdict.comparison = Some(report);
    attempt.write_verdict(c, verdict, verified, handoff)
}

fn current(c: &Context, args: &CheckArgs, attempt: &Attempt) -> Result<(), String> {
    predecessor(c)?;
    if c.declaration.revisions(&c.repo)? != c.revisions {
        return Err("revisions changed during comparison".into());
    }
    obligation::verify(c, &args.work, args.workers, attempt.plan()).map(|_| ())
}

fn predecessor(c: &Context) -> Result<(), String> {
    if super::ledger::predecessor(c)? != super::ledger::working(c)? {
        return Err("reviewed check requires the candidate ledger".into());
    }
    Ok(())
}

fn finish(verdict: &mut Verdict, report: &mut Value, previous: &str, result: Result<(), String>) {
    match result {
        Err(why) => {
            report["reason"] = json!(why);
            verdict.not_judged(
                "solver",
                format!("required solver {}: {why}", report["status"]),
            );
        }
        Ok(()) if report["status"] == "sat" => verdict.settle(
            "solver",
            vec![format!(
                "SAT, replayed input {}",
                report["witness"]["difference"]["case"]
            )],
            "",
        ),
        Ok(()) => verdict.pass(
            "solver",
            format!(
                "{} on {} inputs",
                report["status"], report["domain"]["cases"]
            ),
        ),
    }
    if let Some(first) = report["first"].as_object() {
        let detail = format!(
            "observable difference at input {}, {} event {}",
            first["case"], first["observation"], first["event"]
        );
        verdict.settle("concrete replay", vec![detail], "");
        verdict.result = REFUSED;
    } else if previous == REFUSED {
        verdict.result = REFUSED;
    }
}

#[cfg(not(all(target_os = "linux", target_arch = "x86_64")))]
fn compare(
    _: &Context,
    _: &Path,
    _: &mut Verdict,
    planned: Result<std::path::PathBuf, String>,
    _: &mut Value,
) -> Result<(), String> {
    let platform = "reviewed trial checks require Linux x64";
    Err(match planned {
        Err(reason) => format!("{reason} ({platform})"),
        Ok(_) => platform.into(),
    })
}

#[cfg(all(target_os = "linux", target_arch = "x86_64"))]
fn compare(
    c: &Context,
    out: &Path,
    verdict: &mut Verdict,
    planned: Result<std::path::PathBuf, String>,
    report: &mut Value,
) -> Result<(), String> {
    use super::comparison::{calibrate, enumerate, Outcome};
    let ordinary = verdict.result == ACCEPTED;
    let run = enumerate(&c.repo, &c.revisions.base, &c.revisions.step).map_err(|e| {
        let issue = planned.as_ref().err().cloned().unwrap_or_default();
        format!("{issue} {e}")
    })?;
    let checked = calibrate(&run);
    report["first"] = json!(checked.first());
    report["differences"] = json!(checked.differences().len());
    report["coverage_gaps"] = json!([checked.original().refusal(), checked.candidate().refusal()]);
    if !checked.complete() || !ordinary || planned.is_err() {
        let data = serde_json::to_vec(&checked).map_err(|e| e.to_string())?;
        fs::write(out.join("calibration.json"), data).map_err(|e| e.to_string())?;
        if let Some(first) = checked.first() {
            report["concrete_replay"] = json!(checked.confirm_difference(&first)?);
        }
        let reason = planned.err().unwrap_or_else(|| {
            if ordinary {
                "uncovered effects"
            } else {
                "ordinary checks did not pass"
            }
            .into()
        });
        return Err(format!(
            "{reason}, coverage gaps {}",
            report["coverage_gaps"]
        ));
    }
    run.controls(&c.repo, out, &mut verdict.generated)?;
    report["controls"] = json!("passed");
    report["status"] = json!("inconclusive");
    let solution = checked.solve(&planned?, &out.join("exchange"))?;
    match &solution.outcome {
        Outcome::BoundedUnsat => report["status"] = json!("bounded_unsat"),
        Outcome::Sat { first, witness } => {
            report["status"] = json!("sat");
            report["first_replay"] = json!(first);
            report["witness"] = json!(witness);
        }
    }
    verdict.generated.extend(solution.generated);
    Ok(())
}
