//! Rebuild the only permitted manifest from the selected attempt, committed
//! policy and actual bytes. All pairs share the same calibrated enumeration.
use super::evidence::{self, Files};
use super::{sha256_hex_bytes, Attempt, Context, Expected, Review, Verified};
use crate::step::{obligation, verdict::Verdict};
use serde_json::{json, Value};
use std::path::Path;

fn plan(c: &Context, files: &Files, expected: &Expected) -> Result<Value, String> {
    let bytes = &files["obligation.json"];
    if expected.plan_sha256.as_ref() != Some(&sha256_hex_bytes(bytes)) {
        return Err("unselected obligation".into());
    }
    let obligation = evidence::json(bytes)?;
    let base = evidence::json(&files["baseline.json"])?;
    let review = Review::select(c)?.ok_or("missing required observer")?;
    let pairs = obligation::classify(
        &review.pairs,
        &base["inputs"],
        &c.declaration.language,
        |_| Ok(()),
    )?;
    let required = obligation::required(&base, pairs, Some(obligation["effects"].clone()))?;
    baseline(c, &base, &review)?;
    let submitted = evidence::json(&files["plan.json"])?;
    if required != obligation
        || required["effects"].is_null()
        || submitted["obligation"] != required
        || submitted["receipt"] != "step-plan-v2"
        || submitted["incomplete"] != false
    {
        return Err("invalid required plan or effects".into());
    }
    Ok(required)
}

fn baseline(c: &Context, base: &Value, review: &Review) -> Result<(), String> {
    if base["schema"] != 1
        || base["base"] != c.revisions.base
        || base["review"] != json!(review)
        || base["declaration"] != c.path
        || base["declaration_sha256"]
            != sha256_hex_bytes(&crate::step::revisions::blob(
                &c.repo,
                &c.step_tree[&c.path],
            )?)
    {
        return Err("wrong baseline or policy".into());
    }
    Ok(())
}

fn receipts(files: &Files, required: &Value, report: &Value) -> Result<(), String> {
    for name in ["plan-run.json", "base-run.json", "step-run.json"] {
        let run = evidence::json(&files[name])?;
        if run["receipt"] != "deconvolution-run-v1"
            || run["incomplete"] != false
            || !run["void"].is_null()
        {
            return Err(format!("invalid fault receipt {name}"));
        }
    }
    if let Some(pin) = files.get("pin.json") {
        if required["protection"]["pin_sha256"] != sha256_hex_bytes(pin) {
            return Err("wrong refusal replay".into());
        }
    }
    solution(files, required)?;
    complete(required, report)
}

fn solution(files: &Files, required: &Value) -> Result<(), String> {
    let solution = evidence::json(&files["exchange/solution.json"])?;
    if solution["inputs"] != required["domain"]["cases"]
        || solution["outcome"]["status"] != "bounded_unsat"
        || solution["solver"]["sha256"] != required["solver"]["sha256"]
        || solution["solver"]["version"] != required["solver"]["version"]
        || solution["solver"] != evidence::json(&files["plan.json"])?["preflight"]["solver"]
    {
        return Err("unverified solver exchange".into());
    }
    Ok(())
}

fn complete(required: &Value, report: &Value) -> Result<(), String> {
    if report["protection"] != required["protection"]
        || report["domain"] != required["domain"]
        || report["differences"] != 0
        || report["coverage_gaps"] != json!([null, null])
        || report["controls"] != "passed"
        || report["status"] != "bounded_unsat"
    {
        return Err("incomplete comparison".into());
    }
    Ok(())
}

fn partitions(required: &Value, run: &str) -> Result<Vec<Value>, String> {
    let mut rows = Vec::new();
    let mut seen = std::collections::BTreeSet::new();
    for pair in required["pairs"].as_array().ok_or("missing pairs")? {
        let location = pair["location"].as_str().ok_or("missing pair location")?;
        if !seen.insert(location) || pair["coverage"] != "covered" {
            return Err("duplicate or uncovered pair".into());
        }
        let domain = &required["domain"];
        let counts = domain["count_tuples"].as_u64().ok_or("missing counts")?;
        let high = counts
            + domain["high_product_cases"]
                .as_u64()
                .ok_or("missing high products")?;
        let ranges = [
            ("counts", 0, counts),
            ("high_product", counts, high),
            (
                "histories",
                high,
                domain["cases"].as_u64().ok_or("missing cases")?,
            ),
        ];
        for (partition, start, end) in ranges {
            rows.push(json!({"run":run,"pair":pair,"partition":partition,"start":start,"end_exclusive":end,
                "records":"exchange/calibration.json","result":"exchange/solution.json"}));
        }
    }
    Ok(rows)
}

pub(super) fn names(protected: bool, criteria: bool) -> Vec<&'static str> {
    let mut paths = evidence::GENERATED.to_vec();
    paths.extend([
        "baseline.json",
        "obligation.json",
        "plan.json",
        "plan-run.json",
    ]);
    if protected {
        paths.push("pin.json");
    }
    if criteria {
        paths.push("criteria.json");
    }
    paths
}

pub(super) fn document(
    c: &Context,
    expected: &Expected,
    report: &Value,
    files: &Files,
) -> Result<Vec<u8>, String> {
    let paths = names(
        !report["protection"].is_null(),
        !c.declaration.criteria.is_empty(),
    );
    let mut artifacts = Vec::new();
    for path in paths {
        let data = files
            .get(path)
            .filter(|b| !b.is_empty())
            .ok_or_else(|| format!("missing {path}"))?;
        artifacts.push(json!({"path":path,"bytes":data.len(),"sha256":sha256_hex_bytes(data)}));
    }
    if files.len() != artifacts.len()
        || report["run"] != expected.run
        || report["plan_sha256"] != json!(expected.plan_sha256)
        || expected.step.as_ref() != Some(&c.declaration.step)
        || expected.candidate.as_ref() != Some(&c.revisions.step)
    {
        return Err("unregistered receipt or wrong attempt".into());
    }
    let required = plan(c, files, expected)?;
    receipts(files, &required, report)?;
    let rows = partitions(&required, &expected.run)?;
    let doc = json!({"schema":"step-manifest-v1","run":expected.run,"plan_sha256":expected.plan_sha256,
        "step":expected.step,"base":c.revisions.base,"candidate":expected.candidate,
        "prior_refusal":expected.prior_refusal,"receipts":rows,"artifacts":artifacts});
    serde_json::to_vec_pretty(&doc).map_err(|e| e.to_string())
}

impl Attempt {
    pub(in crate::step) fn publish(
        &self,
        c: &Context,
        work: &Path,
        verdict: &Verdict,
        report: &Value,
    ) -> Result<Verified, String> {
        let id = self.run();
        let mut files = evidence::generated(&work.join("attempts").join(id), &verdict.generated)?;
        evidence::planned(work, &mut files, !report["protection"].is_null())?;
        if !c.declaration.criteria.is_empty() {
            let bytes = evidence::disk(&c.repo, &c.declaration.outputs.evidence)?;
            if verdict.generated.get("criteria.json") != Some(&sha256_hex_bytes(&bytes)) {
                return Err("changed criterion evidence".into());
            }
            files.insert("criteria.json".into(), bytes);
        }
        let doc = document(c, &self.expected, report, &files)?;
        let manifest_sha256 = sha256_hex_bytes(&doc);
        files.insert("manifest.json".into(), doc);
        let root = evidence::root(c, id);
        for (name, data) in files {
            let path = format!("{root}/{name}");
            evidence::put(&c.repo, &path, &data, true)?;
        }
        Ok(Verified {
            expected: self.expected.clone(),
            manifest_sha256,
            verdict_sha256: String::new(),
        })
    }

    pub(in crate::step) fn write_verdict(
        &self,
        c: &Context,
        v: &Verdict,
        mut proof: Option<Verified>,
        handoff: Value,
    ) -> Result<(), String> {
        let bytes = serde_json::to_vec_pretty(v).map_err(|e| e.to_string())?;
        let path = &c.declaration.outputs.verdict;
        evidence::put(&c.repo, path, &bytes, false)?;
        if let Some(p) = &mut proof {
            p.verdict_sha256 = sha256_hex_bytes(&bytes);
            p.validate(c, |name| evidence::disk(&c.repo, name))?;
        }
        self.finish(v.result, &v.reasons, proof, Some(handoff))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn each_reviewed_location_gets_one_complete_ordered_domain() {
        let pair = json!({"location":"src/measure.rs","coverage":"covered"});
        let mut required = crate::step::plan::required("digest", vec![pair.clone()]);
        let rows = partitions(&required, "run").unwrap();
        let ranges: Vec<_> = rows
            .iter()
            .map(|r| json!([r["start"], r["end_exclusive"]]))
            .collect();
        assert_eq!(
            json!(ranges),
            json!([[0, 3962], [3962, 3982], [3982, 4109]])
        );
        assert_ne!(rows, partitions(&required, "another run").unwrap());
        required["pairs"] = json!([pair, pair]);
        assert!(partitions(&required, "run").is_err());
        required["pairs"] = json!([{"location":"src/measure.rs","coverage":"partial"}]);
        assert!(partitions(&required, "run").is_err());
    }
}
