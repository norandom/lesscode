from pathlib import Path
import os
s=Path(os.environ['A'])
def edit(n,old,new):
 p=s/n
 t=p.read_text()
 assert t.count(old)==1,(n,old,t.count(old))
 p.write_text(t.replace(old,new))

p=s/'shared_receipt.rs'
p.write_text('''use super::context::Context;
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
''')
edit('mod.rs','mod reviewed_check;','mod reviewed_check;\nmod shared_receipt;')
edit('reviewed_check.rs','    let mut verified = None;','    report["shared_receipt"] = super::shared_receipt::produce(c, &report);\n    let mut verified = None;')
edit('manifest.rs','pub(super) fn document(\n','pub(super) fn document(\n')
edit('manifest.rs','    files: &Files,\n) -> Result<Vec<u8>, String> {\n    let paths = names(', '    files: &Files,\n    version: &str,\n) -> Result<Vec<u8>, String> {\n    if version != "step-manifest-v1" && version != "step-manifest-v2" {\n        return Err("unsupported manifest version".into());\n    }\n    let paths = names(')
edit('manifest.rs','    let doc = json!({"schema":"step-manifest-v1","run":expected.run,"plan_sha256":expected.plan_sha256,\n        "step":expected.step,"base":c.revisions.base,"candidate":expected.candidate,\n        "prior_refusal":expected.prior_refusal,"receipts":rows,"artifacts":artifacts});','''    let mut doc = json!({"schema":version,"run":expected.run,"plan_sha256":expected.plan_sha256,
        "step":expected.step,"base":c.revisions.base,"candidate":expected.candidate,
        "prior_refusal":expected.prior_refusal,"receipts":rows,"artifacts":artifacts});
    if version == "step-manifest-v2" {
        let shared = crate::step::shared_receipt::produce(c, report);
        if report["shared_receipt"] != shared || shared["status"] != "complete"
            || shared["open"] != json!([]) || required["effects"].is_null() {
            return Err("partial or inconsistent shared receipt".into());
        }
        doc["shared_receipt"] = shared;
    }''')
edit('manifest.rs','let doc = document(c, &self.expected, report, &files)?;', 'let doc = document(c, &self.expected, report, &files, "step-manifest-v2")?;')
edit('evidence.rs','        if super::manifest::document(c, &self.expected, report, &files)? != doc {','''        let schema = json(&doc)?["schema"].as_str().ok_or("missing manifest version")?.to_owned();
        if super::manifest::document(c, &self.expected, report, &files, &schema)? != doc {''')
