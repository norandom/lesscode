from pathlib import Path
import os,shutil
k=Path(os.environ['K'])
a=Path(os.environ['A'])
def edit(name,old,new):
    p=a/(name+'.rs')
    t=p.read_text()
    assert t.count(old)==1,(name,old)
    p.write_text(t.replace(old,new))
shutil.copyfile(k/'invocation.rs',a/'invocation.rs')
edit('mod','mod observation;','mod observation;\npub(crate) mod invocation;')
edit('observation','pub worker: Option<Value>,','pub worker: Option<Value>,\n    #[serde(default)] pub invocation: bool,')
edit('observation','return super::collection::validate', '''if self.invocation {
                if item["observation"]["repair"]!=v["repair"] {return Err("repair differs".into());}
                return super::invocation::validate(rule,&v["run"],&item["observation"],&expected);
            }
            return super::collection::validate''')
edit('verdict','pub collection_plan: Option<serde_json::Value>,','''pub collection_plan: Option<serde_json::Value>,
    #[serde(skip_serializing_if="Option::is_none")]
    pub repair: Option<serde_json::Value>,
    #[serde(skip_serializing_if="Option::is_none")]
    pub fault: Option<serde_json::Value>,''')
edit('verdict','observation_sha256: None,','observation_sha256: None, repair:None, fault:None,')
edit('selection','plan=Some(bytes);','''if c.declaration.observation_v1.as_ref().unwrap().invocation {
            crate::step::invocation::review(c)?;
        }
        plan=Some(bytes);''')
edit('selection','&v.reasons, None, None','&v.reasons, None, v.fault.clone()')
edit('selection','    let file = directory(repo, path)?.join("expected.json");','''    if !v["repair"].is_null() {
        let id=v["repair"]["run"].as_str().ok_or("missing fault run")?;
        if saved(repo,path,id)?!=v["repair"] {return Err("counterexample changed".into());}
    }
    let file = directory(repo, path)?.join("expected.json");''')
with (a/'selection.rs').open('a') as f:f.write('''
fn saved(repo:&Path,path:&str,id:&str)->Result<Value,String>{
    if id.len()!=64 || !id.bytes().all(|c|c.is_ascii_hexdigit()){return Err("invalid fault ID".into());}
    let bytes=std::fs::read(directory(repo,path)?.join(format!("{id}.json"))).map_err(|_|"missing counterexample")?;
    let item:Expected=serde_json::from_slice(&bytes).map_err(|e|e.to_string())?;
    let claim=item.handoff.ok_or("no state counterexample")?;
    if item.run!=id || !matches!(item.status,Status::Refused{..}) || claim["run"]!=id
        || item.candidate.as_deref()!=claim["candidate"].as_str() || item.plan_sha256.as_deref()!=claim["plan"].as_str(){
        return Err("unrelated refusal".into());
    }
    Ok(claim)
}
pub(crate) fn repair(c:&Context)->Result<Option<Value>,String>{
    let Some(o)=c.declaration.observation_v1.as_ref().filter(|o|o.invocation) else{return Ok(None)};
    let Ok(id)=std::env::var("ULS_REPAIR_OF") else{return Ok(None)};
    let proof=saved(&c.repo,&c.path,&id)?;
    let rule=o.worker.as_ref().ok_or("missing worker")?;
    let op=rule["op"].as_str().ok_or("missing op")?;
    let rev=proof["candidate"].as_str().ok_or("missing fault revision")?;
    let tree=crate::step::trees::tree(&c.repo,rev)?;
    let src=revisions::blob(&c.repo,tree.get(op).ok_or("fault file")?)?;
    if !revisions::is_ancestor(&c.repo,rev,&c.revisions.step)? || proof["base"]!=c.revisions.base
        || proof["source"]!=sha256_hex_bytes(&src) || proof["op"]!=op || proof["plan"]!=rule["plan"]
        || tree.get(op)==c.step_tree.get(op) || tree.get(&c.path)!=c.step_tree.get(&c.path){
        return Err("fault origin mismatch".into());
    }
    Ok(Some(proof))
}
''')
edit('check','let mut verdict = Verdict::new(context);','let mut verdict = Verdict::new(context);\\n    verdict.repair=selection::repair(context)?;'.replace('\\n','\n'))
edit('check_runs','let mut d = context.declaration.clone();','''let mut d = context.declaration.clone();
    if d.observation_v1.as_ref().is_some_and(|o|o.invocation){
        d.env.insert("ULS_INVOCATION".into(),"1".into());
    }''')
edit('check_runs','if !ended(verdict, SIDES[index], &done) {','''if !ended(verdict, SIDES[index], &done) {
            if index==1 && matches!(done.ended,Ended::TestsFail(_)){
                if let Some(o)=context.declaration.observation_v1.as_ref().filter(|o|o.invocation){
                    super::invocation::failed(context,&args.work,verdict,o.worker.as_ref().unwrap())?;
                }
            }''')
edit('check_runs','return super::collection::collect','''if contract.invocation {return super::invocation::collect(context,contract,rule,&args.work,verdict);}
            return super::collection::collect''')
r='../adapters/driver/runner'
edit(r,'let unchanged = || run_steps(self.config, &space.tree, &ceiling);','''let events=std::cell::RefCell::new(Vec::new());
        let observed=|phase| crate::step::invocation::pair(self.config,&space.tree,phase,&events,
            |cfg|run_steps(cfg,&space.tree,&ceiling));
        let unchanged=||observed("open");''')
edit(r,'tell(Event::Unchanged(&report));','''if !events.borrow().is_empty(){report.collection=Some(serde_json::json!(*events.borrow()));}
        tell(Event::Unchanged(&report));''')
edit(r,'let closing = self.turns.later_run(worker, unchanged);','let closing = self.turns.later_run(worker, ||observed("close"));')
edit(r,'if report.closing_baseline_passed == Some(true) {','''if !events.borrow().is_empty(){report.collection=Some(serde_json::json!(*events.borrow()));}
        else if report.closing_baseline_passed == Some(true) {''')
