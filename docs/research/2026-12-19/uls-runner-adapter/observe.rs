//! The reviewed observation is independent of the mutation receipt.
use crate::adapters::driver::{config::RunConfig, run_command::{run_run, RunArgs}};
use crate::scope::discovery::inventory;
use crate::specimen_runner::sha256_hex_bytes as digest;
use serde::{Deserialize,Serialize};
use serde_json::{json,Value as V};
use std::fs;
use std::path::Path;
mod binding;
mod events;
mod capture;
type R<T>=Result<T,String>;
fn need(ok:bool,msg:&str)->R<()>{ok.then_some(()).ok_or_else(||msg.to_owned())}
fn read(p:impl AsRef<Path>)->R<String>{fs::read_to_string(p).map_err(|e|e.to_string())}
fn parse(s:&str)->R<V>{serde_json::from_str(s).map_err(|e|e.to_string())}
fn sha(p:impl AsRef<Path>)->R<String>{Ok(digest(&fs::read(p).map_err(|e|e.to_string())?))}
pub(crate) fn oracle()->V{parse(include_str!("../../tests/fixtures/oracle.json")).unwrap()}
pub(crate) fn supported(lang:&str)->bool{matches!(lang,"python"|"javascript")}

pub(crate) struct Project {
    pub key:&'static str, pub file:&'static str,pub test:&'static str,
    pub method:&'static str,pub observer:&'static str,pub input:&'static str
}
impl Project {
    pub fn select(lang:&str)->R<Self>{
        match lang {
            "python"=>Ok(Self{key:"py",file:"more_itertools/more.py",test:"tests/test_more.py",
                method:"relative_seek",observer:"capture_worker.py",input:"relative_seek(1)"}),
            "javascript"=>Ok(Self{key:"js",file:"index.js",test:"test.js",
                method:"enqueue",observer:"watch.cjs",input:"enqueue(undefined)"}),
            _=>Err("missing observer".into())
        }
    }
    pub fn command(&self,argv:&[String])->bool{argv==["python","/trial/probe.py",self.key]}
}
#[derive(Serialize,Deserialize)]
#[serde(deny_unknown_fields)]
struct Invocation {
    calls:Vec<u64>,states:Vec<V>,loaded:(String,String),test:(String,String),
    status:i32,matches_reference:bool,attempt:String,mutated:bool,events_sha256:String,
    log_sha256:String,controls:Vec<String>
}
#[derive(Serialize)]
struct Observation {
    selection:V,invocations:Vec<Invocation>,gap:Option<String>,publication:bool
}
#[derive(Serialize)]
pub(crate) struct Arm {
    worker:Observation,pub killed:bool,pub exit:u8,receipt_sha256:String
}
impl Arm {
    pub fn different(&self)->bool{self.worker.gap.as_deref()==Some("observed difference")}
    pub fn states(&self)->R<&[V]>{
        let first=self.worker.invocations.first().ok_or("no state")?;
        Ok(&first.states)
    }
}
pub(crate) fn execute(dir:&Path,mut spec:V)->R<Arm>{
    let source=dir.join("src");
    let selection=inventory::read(&source,None)?;
    spec["source_root"]=json!(source);
    spec["expect_snapshot"]=json!(selection.snapshot);
    let args=RunArgs{config:dir.join("config.json"),work:dir.join("work"),
        workers:Some(1),annotations:None,no_reuse:true,only:vec![1],out:dir.join("receipt.json")};
    fs::write(&args.config,spec.to_string()).map_err(|e|e.to_string())?;
    let config=RunConfig::read(&args.config)?;
    let plan=binding::before(&config,&args)?;
    let file=args.out.clone();
    let result=run_run(args);
    let receipt=parse(&read(file)?)?;
    let code=match result{
        Ok(value)=>value,
        Err(reason) if receipt["void"].is_string()=>{fs::write(dir.join("run.log"),reason).map_err(|e|e.to_string())?;3},
        Err(e)=>return Err(e)
    };
    need(receipt["review"]["snapshot"]==selection.snapshot &&
         receipt["source_files_sha256"][&config.files[0]]==plan["definitions"][0]["digest"],"driver identity")?;
    let worker=capture::collect(&config,plan,&receipt)?;
    let exit=if code==0 && worker.gap.is_some(){2}else{code};
    let killed=receipt["counts_by_class"]["killed"]==1 && exit==0;
    let arm=Arm{worker,killed,exit,receipt_sha256:digest(receipt.to_string().as_bytes())};
    fs::write(dir.join("observation.json"),serde_json::to_vec(&arm).unwrap()).map_err(|e|e.to_string())?;
    Ok(arm)
}
