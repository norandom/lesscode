use super::context::Context;
use serde_json::{json, Value};

pub(super) fn produce(c: &Context, report: &Value) -> Value {
    let gaps = report["coverage_gaps"].as_array().cloned().unwrap_or_default();
    let mut open = Vec::new();
    for (index, gap) in gaps.iter().enumerate() {
        if !gap.is_null() { open.push(json!({"side":index,"gap":gap})); }
    }
    if report["status"] != "bounded_unsat" {
        open.push(json!({"kind":"comparison","status":report["status"]}));
    }
    if report["differences"] != 0 {
        open.push(json!({"kind":"difference","count":report["differences"]}));
    }
    json!({"schema":"step-shared-receipt-v2", "run":report["run"],
        "language":c.declaration.language, "step":c.declaration.step,
        "candidate":c.revisions.step, "source":c.hashes_of(&c.step_tree).scope,
        "tests":c.hashes_of(&c.step_tree).tests,
        "effects":report["coverage_gaps"],
        "status":if open.is_empty() {"complete"} else {"partial"}, "open":open})
}
