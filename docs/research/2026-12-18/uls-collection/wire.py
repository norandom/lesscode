from pathlib import Path
import os,shutil
k=Path(os.environ['K'])
a=Path(os.environ['A'])
def edit(file,old,new):
    p=a/(file+'.rs')
    t=p.read_text()
    assert t.count(old)==1,(file,old)
    p.write_text(t.replace(old,new))
shutil.copyfile(k/'collection.rs',a/'collection.rs')
edit('mod','mod observation;','mod observation;\npub(crate) mod collection;')
r='../adapters/driver/runner'
edit(r,'pub struct WorkerReport {','''pub struct WorkerReport {
    #[serde(skip_serializing_if="Option::is_none")]
    pub collection: Option<serde_json::Value>,''')
edit(r,'report.closing_failure = failure(&closing);','''report.closing_failure = failure(&closing);
        if report.closing_baseline_passed == Some(true) {
            report.collection = crate::step::collection::worker(self.config, &space.tree, &closing.last().unwrap().1.output);
        }''')
edit('observation','pub select_run: bool,','pub select_run: bool,\n    pub worker: Option<Value>,')
edit('observation','fn expected(','pub(super) fn expected(')
edit('observation','if d.criteria.len() != 1','''if self.worker.is_some() && (!self.select_run || !d.is_test_path("derive.json")) {
            return Err("worker needs selected plan".into());
        }
        if d.criteria.len() != 1''')
edit('observation','let rows = json!', '''if let Some(rule)=&self.worker {
            let item=&e["criteria"][0];
            if v["collection_plan"]!=rule["plan"] || item["passed"]!=true || item["id"]!=c.id
                || item["exit_code"]!=0 || item["command"]!=json!(c.command) {
                return Err("worker contract mismatch".into());
            }
            return super::collection::validate(rule,&v["run"],&item["observation"],expected.trim_end_matches('\\n'));
        }
        let rows = json!''')
edit('verdict','pub observation_sha256: Option<String>,','''pub observation_sha256: Option<String>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub collection_plan: Option<serde_json::Value>,''')
edit('verdict','observation_sha256: None,','''observation_sha256: None,
            collection_plan: context.declaration.observation_v1.as_ref().and_then(|o|o.worker.as_ref()).map(|r|r["plan"].clone()),''')
edit('selection','selected.bind(&c.declaration.step, &c.revisions.step, None)','''let mut plan = None;
    if let Some(rule) = c.declaration.observation_v1.as_ref().and_then(|o|o.worker.as_ref()) {
        let bytes = revisions::blob(&c.repo,c.step_tree.get("derive.json").ok_or("missing worker plan")?)?;
        if rule["plan"]!=sha256_hex_bytes(&bytes) {return Err("changed worker plan".into());}
        plan=Some(bytes);
    }
    selected.bind(&c.declaration.step, &c.revisions.step, plan.as_deref())''')
edit('selection','if selected.run.len() != 64','''if serde_json::json!(selected.plan_sha256)!=v["collection_plan"] || selected.run.len() != 64''')
edit('check_runs','request: Request,','request: Request,\n    id: Option<&str>,')
edit('check_runs','run(&context.declaration, &args.work, request)','''let mut d = context.declaration.clone();
    if let Some(rule)=d.observation_v1.as_ref().and_then(|o|o.worker.as_ref()) {
        d.env.insert("ULS_RUN".into(),id.ok_or("no worker run")?.to_owned());
        d.env.insert("ULS_SIDE".into(),request.name.to_owned());
        d.env.insert("ULS_ADAPTER".into(),rule["adapter"].as_str().ok_or("missing adapter")?.to_owned());
    }
    run(&d, &args.work, request)''')
edit('check_runs','index, request, watch)?;', 'index, request, verdict.run.as_deref(), watch)?;')
edit('check_runs','let built = args.work.join("step-run")','''if let Some(contract)=&context.declaration.observation_v1 {
        if let Some(rule)=&contract.worker {
            return super::collection::collect(context,contract,rule,&args.work,verdict);
        }
    }
    let built = args.work.join("step-run")''')
