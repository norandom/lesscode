use super::{context::Context,observation::Contract,verdict::{Verdict,CriterionEvidence}};
use crate::adapters::driver::{config::RunConfig,first_run::Steps,process};
use crate::specimen_runner::sha256_hex_bytes as sha;
use serde_json::{json,Value};
use std::{fs,path::Path,time::{Duration,Instant},cell::RefCell};

fn require(b:bool,msg:&str)->Result<(),String>{if b {Ok(())} else {Err(msg.into())}}
fn parse(b:&[u8])->Result<Value,String>{serde_json::from_slice(b).map_err(|e|e.to_string())}
fn read(p:&Path)->Result<Vec<u8>,String>{fs::read(p).map_err(|e|e.to_string())}

pub fn review(c:&Context)->Result<(),String>{
    let d=&c.declaration;
    let refs=parse(&read(Path::new("/kit/review.json"))?)?;
    let pin=&refs[&d.language];
    let mut doc=parse(&super::revisions::blob(&c.repo,&c.step_tree[&c.path])?)?;
    doc["base"]=Value::Null;
    require(doc==pin["doc"] && json!(c.base_tree)==pin["tree"],"unreviewed declaration or base")?;
    let rule=&doc["observation_v1"]["worker"];
    let mut files=Vec::new();
    for file in ["observe.py","runner.sh","trace.mjs","controls.py","measure.py","common.py"]{
        files.extend(read(&Path::new("/kit").join(file))?);
    }
    require(sha(&files)==rule["adapter"],"observer differs from review")?;
    for (name,oid) in &c.base_tree {
        if rule["op"]!=*name && !matches!(name.as_str(),"boundary/src/bin/uuid"|"boundary/src/uuid-bin.ts"){
            require(c.step_tree.get(name)==Some(oid),"changed reviewed input")?;
        }
    }
    Ok(())
}

pub fn pair(cfg:&RunConfig,tree:&Path,phase:&str,events:&RefCell<Vec<Value>>,
            execute:impl Fn(&RunConfig)->Steps)->Steps {
    let plain=execute(cfg);
    if !cfg.env.contains_key("ULS_INVOCATION") {return plain;}
    let mut spec=cfg.clone();
    let tag=format!("{}-{}-{}-{}",cfg.env["ULS_RUN"],cfg.env["ULS_SIDE"],phase,events.borrow().len());
    spec.env.insert("ULS_TAG".into(),tag.clone());
    let helper=|mode:&str|process::run(&["python3","-B","/kit/observe.py",mode].map(String::from),
        tree,&spec.env,Duration::from_secs(cfg.timeout_ceiling_s));
    let begin=Instant::now();
    let pre=helper("prepare");
    if !pre.passed(){
        events.borrow_mut().push(json!({"error":pre.output}));
        return vec![("build",pre)];
    }
    let measured=execute(&spec);
    let p=&plain.last().unwrap().1;
    let m=&measured.last().unwrap().1;
    let file=tree.join(".observed");
    let payload=json!([p.output,m.output]);
    let saved=fs::write(&file,payload.to_string()).is_ok();
    let after=helper("finish");
    let mut record=parse(after.output.as_bytes()).unwrap_or_else(|_|json!({"error":after.output}));
    record["ok"]=json!(saved && after.passed() && p.exit_code==m.exit_code
        && !p.timed_out && !m.timed_out && record["id"]==tag);
    record["exit"]=json!(m.exit_code);
    record["phase"]=json!(phase);
    record["output"]=json!(sha(m.output.as_bytes()));
    let seconds=|v:&Steps|v.iter().map(|(_,x)|x.seconds).sum::<f64>();
    record["seconds"]=json!([seconds(&plain),seconds(&measured),begin.elapsed().as_secs_f64()]);
    let ok=record["ok"]==true;
    events.borrow_mut().push(record);
    if !ok {
        let mut failed=after;
        failed.exit_code=Some(3);
        return vec![("build",failed)];
    }
    measured
}

fn valid(e:&Value,rule:&Value,run:&Value,side:&str,n:usize,phase:&str)->bool{
    let id=format!("{}-{side}-{phase}-{n}",run.as_str().unwrap_or(""));
    e["ok"]==true && e["phase"]==phase && e["id"]==id && e["pid"].as_u64().unwrap_or(0)>0
        && e["events"]==rule["events"] && e["plan"]==rule["plan"] && e["plain"]==e["actual"]
        && e["loaded"].as_object().is_some_and(|x|!x.is_empty() && x.values()
           .all(|v|v.as_str().is_some_and(|s|s.len()==64)))
}

pub fn failed(c:&Context,work:&Path,v:&mut Verdict,rule:&Value)->Result<(),String>{
    let raw=read(&work.join("step-run.json"))?;
    let r=parse(&raw)?;
    let calls=&r["workers"][0]["collection"];
    let op=rule["op"].as_str().ok_or("missing op")?;
    let expected=c.text(&c.base_tree,"reference.txt")?;
    let first=&calls[0];
    if calls.as_array().is_some_and(|a|!a.is_empty() && a.iter().enumerate().all(|(i,e)|
        valid(e,rule,&json!(v.run),"step",i,"open") && e["exit"]!=0 && e["actual"]==first["actual"]
        && e["actual"]!=expected.trim_end() && e["files"][op]==r["source_files_sha256"][op])){
        v.fault=Some(json!({"run":v.run,"candidate":v.revision,"base":v.base,"plan":rule["plan"],
            "op":op,"source":first["files"][op],"actual":first["actual"],"expected":expected,
            "receipt":sha(&raw),"input":first["plan"],"events":first["events"]}));
    }else{
        v.not_judged("invocation","unconfirmed counterexample");
    }
    Ok(())
}

pub fn validate(rule:&Value,run:&Value,obs:&Value,expected:&str)->Result<(),String>{
    require(obs["receipt"]=="invocation-v3" && obs["plan"]==rule["plan"]
        && run.is_string() && obs["run"]==*run,"missing invocation")?;
    let f=&obs["repair"];
    require(f["plan"]==rule["plan"] && f["op"]==rule["op"] && f["expected"]==expected
        && f["actual"].is_string() && f["actual"]!=expected.trim_end()
        && f["events"]==rule["events"],"repair does not match the fault")?;
    let mut unresolved=false;
    for side in ["base","step"] {
        let x=&obs[side];
        require(x["pack"]==rule["pack"] && x["calls"].as_array().is_some_and(|a|a.len()==2)
            && x["sha256"].is_string() && x["config"].is_string() && x["tests"].is_string(),"missing run")?;
        for (i,phase) in ["open","close"].iter().enumerate(){
            let e=&x["calls"][i];
            require(valid(e,rule,run,side,i,phase) && e["files"]==rule["files"]
                && e["actual"]==expected.trim_end() && e["exit"]==0,"invocation mismatch")?;
            if !rule["cross"].is_null(){
                require(e["cross"]["observed"]==rule["cross"],"crossing changed")?;
            }
        }
        unresolved |= x["complete"]!=true;
    }
    require(!unresolved,"required mutation unresolved")
}

pub fn collect(c:&Context,contract:&Contract,rule:&Value,work:&Path,v:&mut Verdict)->Result<(),String>{
    let expected=contract.expected(&c.repo,&c.step_tree).ok_or("missing reference")?;
    let mut obs=json!({"receipt":"invocation-v3","run":v.run,"plan":rule["plan"],"repair":v.repair});
    for side in ["base","step"]{
        let file=format!("{side}-run.json");
        let bytes=read(&work.join(&file))?;
        require(v.generated.get(&file)==Some(&sha(&bytes)),"run digest changed")?;
        let r=parse(&bytes)?;
        let w=&r["workers"][0];
        let op=rule["op"].as_str().ok_or("missing source")?;
        let complete=r["incomplete"]==false && r["void"].is_null() && w["worker"]==1
            && w["closing_baseline_passed"]==true && r["workers"].as_array().is_some_and(|a|a.len()==1)
            && r["source_files_sha256"][op]==rule["files"][op]
            && r["mutants"].as_array().is_some_and(|a|!a.is_empty() && a.iter().all(|m|
                matches!(m["class"].as_str(),Some("killed"|"survived")) && m["worker"]==1
                && m["reused_from"].is_null() && m["sha256"].is_string()));
        obs[side]=json!({"sha256":sha(&bytes),"complete":complete,"counts":r["counts_by_class"],
            "pack":r["pack_sha256"],"config":r["config_sha256"],"tests":r["test_files_sha256"],
            "calls":w["collection"]});
    }
    let result=validate(rule,&json!(v.run),&obs,&expected);
    let passed=result.is_ok();
    match result{
        Ok(())=>v.pass("invocation","both invocations and repair verified"),
        Err(why) if why=="crossing changed"=>v.settle("invocation",vec![why],""),
        Err(why)=>v.not_judged("invocation",why)
    }
    let row=&c.declaration.criteria[0];
    v.write_evidence(c,vec![CriterionEvidence{observation:Some(obs),id:row.id.clone(),
        command:row.command.clone(),exit_code:Some(if passed{0}else{1}),passed}])
}
