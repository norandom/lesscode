//! H-ULS-351 only. A single pinned local review, no SG56 model.
use super::{Attempt,Context,Expected,Status,Verified,Review,sha256_hex_bytes as sha,evidence};
use crate::step::{obligation,trees,revisions,verdict,plan::PlanArgs,check::CheckArgs};
use std::{fs,process::Command,path::Path};
use serde_json::{json,Value as V};
type R<T>=Result<T,String>;
fn need(ok:bool,msg:&str)->R<()>{ok.then_some(()).ok_or_else(||msg.to_string())}
fn bytes(p:impl AsRef<Path>)->R<Vec<u8>>{fs::read(p).map_err(|e|e.to_string())}
fn save(p:impl AsRef<Path>,v:&V)->R<()> {fs::write(p,v.to_string()).map_err(|e|e.to_string())}
fn parse(s:&[u8])->R<V>{serde_json::from_slice(s).map_err(|e|e.to_string())}
fn digest(v:&V)->String {sha(v.to_string().as_bytes())}
fn oracle()->V{serde_json::from_str(include_str!("/trial/oracle.json")).unwrap()}
pub(in crate::step) fn active(c:&Context)->bool{c.declaration.observer.as_deref()==Some("uls-351")}
fn selection(c:&Context)->R<V>{
    let d=&c.declaration;
    obligation::mapping(c)?;
    evidence::outputs(c)?;
    let review=Review::select(c)?.ok_or("no review")?;
    let py=d.language=="python";
    let (lang,file,test,method)=if py {("py","more_itertools/more.py","tests/test_more.py","relative_seek")}
        else {("js","index.js","test.js","enqueue")};
    need((py || d.language=="javascript") && d.scope==[file] && d.test_paths==[test]
         && d.test==["python","/trial/probe.py",lang] && d.focus[file]==[method] && d.env.is_empty()
         && review.pairs.len()==1 && review.pairs[0].observations==["ordered-state"]
         && review.tools==serde_json::from_value(oracle()["tools"].clone()).unwrap(),"closed review")?;
    for p in trees::changed_paths(&c.base_tree,&c.step_tree){
        need(p==file || p==test || p==c.path,"unexpected change")?;
    }
    let h=|tree:&trees::Tree,name:&str|->R<String>{Ok(sha(&revisions::blob(&c.repo,&tree[name])?))};
    let tests=h(&c.step_tree,test)?;
    need(oracle()[lang][1]["test"]==tests && oracle()[lang][0]["test"]==h(&c.base_tree,test)?,"test selection")?;
    let binary=std::env::current_exe().map_err(|e|e.to_string())?;
    Ok(json!({"lang":lang,"language":d.language,"source":file,"method":method,"test":test,
      "tests":tests,"base":h(&c.base_tree,file)?,"step":h(&c.step_tree,file)?,
      "baseline":c.revisions.base,"candidate":c.revisions.step,"command":d.test,
      "review":review,"tree":digest(&json!(c.step_tree)),"compiled_pack_grammar_adapter":sha(&bytes(binary)?),
      "oracle":digest(&oracle()),"mutant":1,"bounds":"one protected input, two declarations, no solver model"}))
}
pub(in crate::step) fn plan(c:&Context,args:&PlanArgs)->R<u8>{
    let v=selection(c)?;
    fs::create_dir_all(&args.work).map_err(|e|e.to_string())?;
    save(args.work.join("obligation.json"),&v)?;
    save(&args.out,&v)?;
    Ok(0)
}

fn arm(c:&Context,p:&V,run:&str,side:&str)->R<V>{
    let ticket=format!("{run}-{side}");
    let out=Path::new("/trial/raw").join(&ticket);
    fs::create_dir(&out).map_err(|e|e.to_string())?;
    let src=out.join("src");
    let d=&c.declaration;
    if side=="base" {
        trees::pin_copy(&c.repo,&c.revisions.base,&c.revisions.step,|s|d.is_test_path(s),&src)?;
    } else {
        trees::fresh_copy(&c.repo,&c.revisions.step,&src)?;
        if side=="upstream" {
            let path=&d.test_paths[0];
            fs::write(src.join(path),revisions::blob(&c.repo,&c.base_tree[path])?).map_err(|e|e.to_string())?;
        }
    }
    let exe=std::env::current_exe().map_err(|e|e.to_string())?;
    let inv=Command::new(&exe).args(["deconvolute","inventory","--root"]).arg(&src)
        .args(["--lang",&d.language,"--file",&d.scope[0]]).output().map_err(|e|e.to_string())?;
    need(inv.status.success(),"inventory")?;
    let mut test=d.test.clone();
    test.push(ticket);
    let drop=side=="step" && std::env::var_os("TRIAL_DROP").is_some();
    let config=json!({"language":d.language,"source_root":src,"files":d.scope,"functions":d.focus,
        "test_paths":d.test_paths,"test":test,"expect_snapshot":parse(&inv.stdout)?["snapshot"],
        "env":{"ALTERNATE":"0","PROTECTED":if side=="upstream"{"0"}else{"1"},"DROP":if drop{"1"}else{"0"}},
        "timeout_floor_s":90,"timeout_ceiling_s":90});
    save(out.join("config.json"),&config)?;
    let result=Command::new("timeout").arg("180").arg(exe).args(["deconvolute","run","--config"])
        .arg(out.join("config.json")).args(["--workers","1","--only","1","--work"])
        .arg(out.join("work")).arg("--out").arg(out.join("receipt.json")).arg("--no-reuse")
        .output().map_err(|e|e.to_string())?;
    fs::write(out.join("run.log"),[result.stdout,result.stderr].concat()).map_err(|e|e.to_string())?;
    let receipt=parse(&bytes(out.join("receipt.json"))?)?;
    let w=&receipt["review"]["worker"];
    let ok=receipt["counts_by_class"]["killed"]==1 && result.status.success();
    need(w["selection"]["choice"]==0 && w["selection"]["definitions"][0]["digest"]==p[if side=="base"{"base"}else{"step"}],"worker binding")?;
    Ok(json!({"worker":w,"killed":ok,"exit":result.status.code(),"receipt_sha256":digest(&receipt)}))
}

// Preserve the first confirmed difference through an intervening refusal.
fn chain(c:&Context,p:&V,prior:Option<&str>)->R<V>{
    let Some(id)=prior else{return Ok(V::Null)};
    let last=Attempt::refusal(c,id)?;
    let root=last["root"].as_str().ok_or("no root")?;
    let first=Attempt::refusal(c,root)?;
    for (row,key) in [(&last,id),(&first,root)]{
        need(row["id"]==key && row["base"]==p["baseline"] && row["tests"]==p["tests"]
            && row["root"]==root && row["before"]!=row["after"] && row["source"]==p["source"],"wrong predecessor")?;
    }
    need(first["prior"].is_null() && (root==id || last["prior"]==root),"chain mismatch")?;
    Ok(json!({"first":first,"latest":last}))
}
fn shared(p:&V,id:&str,obs:&V)->R<V>{
    let mut open=Vec::new();
    let mut sides=json!({});
    for side in ["base","step"] {
        let w=&obs[side]["worker"];
        let s=&w["selection"];
        let calls=w["invocations"].as_array().ok_or("calls")?;
        need(s["ticket"]==format!("{id}-{side}") && s["choice"]==0 &&
            s["definitions"][0]["digest"]==p[side] && s["test_sha"]==p["tests"]
            && s["expected"]==oracle()[p["lang"].as_str().unwrap()][1],"attempt or worker changed")?;
        let mut refs=vec![];
        if !w["gap"].is_null() || calls.len()!=3 || obs[side]["killed"]!=true || obs[side]["exit"]!=0 {
            open.push(json!({"side":side,"kind":"worker-incomplete","reason":w["gap"]}));
        }
        let path=format!("/{side}/worker/invocations");
        for (i,call) in calls.iter().enumerate(){
            need(call["test"]==json!([p["test"],p["tests"]]) && call["loaded"][0]==p["source"],"load")?;
            if !call["mutated"].as_bool().ok_or("mutation")? {
                need(call["loaded"][1]==p[side],"source")?;
                if call["states"]!=s["expected"]["states"] || call["status"]!=0 {
                    open.push(json!({"side":side,"kind":"difference","call":i}));
                }
            }
            refs.push(json!({"effects":format!("{path}/{i}/states"),"effects_sha256":digest(&call["states"]),
                "loaded":format!("{path}/{i}/loaded"),"loaded_sha256":digest(&call["loaded"])}));
        }
        sides[side]=json!({"source":p[side],"test":p["tests"],"calls":path,"references":refs});
    }
    Ok(json!({"schema":"uls-shared-v2","language":p["language"],"run":id,"sides":sides,
        "status":if open.is_empty(){"complete"}else{"partial"},"open":open}))
}
fn verdict_for(id:&str,p:&V,e:&V,result:&str)->V{
    json!({"comparison":{"run":id,"plan_sha256":digest(p),"status":"no-model"},
        "candidate":p["candidate"],"manifest_sha256":digest(e),"result":result})
}
pub(in crate::step) fn check(c:&Context,a:Attempt,args:&CheckArgs)->R<u8>{
    let p=selection(c)?;
    need(a.plan()==Some(digest(&p).as_str()),"stale plan")?;
    let id=a.run();
    let history=chain(c,&p,a.prior())?;
    let mut obs=json!({});
    if history.is_null(){
        obs["upstream"]=arm(c,&p,id,"upstream")?;
        need(obs["upstream"]["killed"]==true,"upstream did not pass")?;
    }
    obs["base"]=arm(c,&p,id,"base")?;
    need(obs["base"]["killed"]==true,"invalid baseline")?;
    obs["step"]=arm(c,&p,id,"step")?;
    let compact=shared(&p,id,&obs)?;
    let failed=obs["step"]["worker"]["gap"]=="observed difference";
    let partial=compact["status"]=="partial";
    let (rc,result)=if failed{(1,verdict::REFUSED)}else if partial{(2,verdict::NOT_JUDGED)}else{(0,verdict::ACCEPTED)};
    let mut handoff=None;
    if failed {
        let before=&obs["base"]["worker"]["invocations"][0]["states"];
        let after=&obs["step"]["worker"]["invocations"][0]["states"];
        need(obs["step"]["exit"]==3 && before!=after,"no difference")?;
        let index=before.as_array().unwrap().iter().zip(after.as_array().unwrap()).position(|(x,y)|x!=y).ok_or("position")?;
        handoff=Some(json!({"id":id,"root":history["first"]["id"].as_str().unwrap_or(id),"prior":a.prior(),
            "before":before,"after":after,"first_difference":index,"base":p["baseline"],"candidate":p["candidate"],
            "tests":p["tests"],"source":p["source"],"input":if p["lang"]=="py"{"relative_seek(1)"}else{"enqueue(undefined)"}}));
    }
    let doc=json!({"plan":p,"history":history,"observations":obs,"invocation":compact,"witness":handoff});
    let v=verdict_for(id,&p,&doc,result);
    let o=&c.declaration.outputs;
    save(c.repo.join(&o.evidence),&doc)?;
    save(c.repo.join(&o.verdict),&v)?;
    let mut proof=None;
    if rc==0 {
        proof=Some(Verified{expected:a.expected.clone(),manifest_sha256:digest(&doc),verdict_sha256:digest(&v)});
    }else if rc==2{
        handoff=Some(json!({"manifest":digest(&doc),"verdict":digest(&v)}));
    }
    a.finish(result,&[compact["open"].to_string()],proof,handoff)?;
    println!("{id}: {result}");
    Ok(rc)
}

pub(super) fn partial(expected:Expected)->R<Verified>{
    let h=expected.handoff.as_ref().ok_or("interrupted check")?;
    Ok(Verified{manifest_sha256:h["manifest"].as_str().ok_or("manifest")?.to_owned(),
        verdict_sha256:h["verdict"].as_str().ok_or("verdict")?.to_owned(),expected})
}
pub(super) fn validate(c:&Context,proof:&Verified,mut read:impl FnMut(&str)->R<Vec<u8>>)->R<V>{
    let o=&c.declaration.outputs;
    let data=read(&o.evidence)?;
    let decision=read(&o.verdict)?;
    let (e,v)=(parse(&data)?,parse(&decision)?);
    let selected=&proof.expected;
    let p=selection(c)?;
    need(selected.candidate.as_ref()==Some(&c.revisions.step) && selected.step.as_ref()==Some(&c.declaration.step)
        && selected.plan_sha256==Some(digest(&p)) && e["plan"]==p,"stale selection")?;
    need(e["history"]==chain(c,&p,selected.prior_refusal.as_deref())?,"different history")?;
    let compact=shared(&p,&selected.run,&e["observations"])?;
    need(e["invocation"]==compact,"unsupported or inconsistent invocation")?;
    let complete=compact["status"]=="complete";
    let result=if complete{verdict::ACCEPTED}else{verdict::NOT_JUDGED};
    need(v==verdict_for(&selected.run,&p,&e,result),"decision mismatch")?;
    need(sha(&data)==proof.manifest_sha256 && sha(&decision)==proof.verdict_sha256,"unselected bytes")?;
    need(complete,"partial observation has open obligations")?;
    need(matches!(selected.status,Status::Complete{..}),"incomplete selection")?;
    Ok(v)
}
