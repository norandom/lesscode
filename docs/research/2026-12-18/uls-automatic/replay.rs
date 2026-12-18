use crate::step::{check_runs::judge_by_runs,invocation,trees};
use crate::adapters::driver::{pack::Pack,workspace::check_separate};
use std::fs;

fn result_dir(c:&Context,run:&str)->Result<PathBuf,String>{
    if run.len()!=64 || !run.bytes().all(|b|b.is_ascii_hexdigit()) {return Err("invalid run".into())}
    Ok(directory(&c.repo,&c.path)?.join("results").join(run))
}

pub(crate) fn output(c:&Context,v:&Verdict,file:&str)->Result<PathBuf,String>{
    if c.declaration.observation_v1.as_ref().is_some_and(|o|o.reviewed.is_some()){
        let dir=result_dir(c,v.run.as_deref().ok_or("missing selected run")?)?;
        fs::create_dir_all(&dir).map_err(|e|e.to_string())?;
        return Ok(dir.join(Path::new(file).file_name().ok_or("missing output name")?))
    }
    Ok(c.repo.join(file))
}

fn predecessor(c:&Context,op:&str)->Result<Context,String>{
    let commit=revisions::commit_object(&c.repo,&c.revisions.step)?;
    let parents:Vec<_>=std::str::from_utf8(&commit).map_err(|e|e.to_string())?.lines()
        .take_while(|line|!line.is_empty()).filter_map(|line|line.strip_prefix("parent ")).collect();
    let parent=match parents.as_slice(){
        []=>return Err("missing predecessor, restore reviewed history and recheck".into()),
        [p]=>*p,
        _=>return Err("ambiguous predecessor, review a single repair parent".into()),
    };
    let tree=trees::tree(&c.repo,parent).map_err(|_|"missing predecessor, restore reviewed history and recheck")?;
    if tree.get(&c.path)!=c.step_tree.get(&c.path) || tree.get(op)==c.base_tree.get(op) {
        return Err("missing protected predecessor, restore reviewed history and recheck".into())
    }
    if tree.get(op)==c.step_tree.get(op) || !revisions::is_ancestor(&c.repo,&c.revisions.base,parent)? {
        return Err("need a distinct repair of the reviewed predecessor".into())
    }
    let mut revisions=c.revisions.clone();
    revisions.step=parent.to_owned();
    let old=Context{repo:c.repo.clone(),path:c.path.clone(),declaration:c.declaration.clone(),
        revisions,base_tree:c.base_tree.clone(),step_tree:tree};
    invocation::review(&old)?;
    Ok(old)
}

pub(crate) fn replay(c:&Context,args:&CheckArgs,pack:&Pack,selected:&Attempt)->Result<Value,String>{
    check_separate(&c.repo,&args.work)?;
    let rule=c.declaration.observation_v1.as_ref().and_then(|o|o.worker.as_ref()).ok_or("missing policy")?;
    let op=rule["op"].as_str().ok_or("missing operation")?;
    let old=predecessor(c,op)?;
    let mut historical=args.clone();
    historical.work=args.work.join("historical");
    let mut failed=Verdict::new(&old);
    let id=super::fresh_id();
    failed.run=Some(id.clone());
    eprintln!("replaying protected predecessor {}",old.revisions.step);
    judge_by_runs(&old,pack,&historical,&mut failed,None)?;
    failed.write(&old)?;
    if failed.exit_code()!=1 || failed.fault.is_none(){
        return Err("predecessor did not reproduce a state fault, inspect historical results and recheck".into())
    }
    let proof=failed.fault.clone().unwrap();
    let source=revisions::blob(&c.repo,old.step_tree.get(op).ok_or("missing historical source")?)?;
    if proof["candidate"]!=old.revisions.step || proof["run"]!=id || proof["base"]!=c.revisions.base
        || proof["op"]!=op || proof["plan"]!=rule["plan"] || proof["source"]!=sha256_hex_bytes(&source)
        || proof["actual"]==proof["expected"] {
        return Err("historical counterexample mismatch".into())
    }
    let mut entry=selected.expected.clone();
    entry.run=id.clone();
    entry.candidate=Some(old.revisions.step);
    entry.status=Status::Refused{reasons:failed.reasons};
    entry.handoff=Some(proof.clone());
    selected.expected.require_current(&selected.dir).map_err(|e|e.to_string())?;
    let bytes=serde_json::to_vec(&entry).map_err(|e|e.to_string())?;
    super::save(&selected.dir,&format!("{id}.json"),&bytes).map_err(|e|e.to_string())?;
    if saved(&c.repo,&c.path,&id)?!=proof {return Err("historical record changed".into())}
    Ok(proof)
}

// Only explicit record writes the selected private results into the checkout.
pub(crate) fn present(c:&Context)->Result<(),String>{
    let Some(o)=&c.declaration.observation_v1 else{return Ok(())};
    let Some(policy)=&o.reviewed else{return Ok(())};
    let out=&c.declaration.outputs;
    let v=c.repo.join(&out.verdict);
    let e=c.repo.join(&out.evidence);
    if v.exists() || e.exists(){return Ok(())}
    let path=directory(&c.repo,&c.path)?.join("expected.json");
    let raw=fs::read(path).map_err(|_|"missing local selection, run step check")?;
    let state:Expected=serde_json::from_slice(&raw).map_err(|e|e.to_string())?;
    if !matches!(state.status,Status::Observed{..}) || state.candidate.as_deref()!=Some(&c.revisions.step) {
        return Err("no completed local repair for this revision, run step check".into())
    }
    invocation::current(&c.declaration.language,policy,&serde_json::json!(c.revisions.base))?;
    let dir=result_dir(c,&state.run)?;
    let read=|name:&str|fs::read(dir.join(name)).map_err(|_|"missing private result, run step check");
    let verdict=read("verdict.json")?;
    let data:Value=serde_json::from_slice(&verdict).map_err(|e|e.to_string())?;
    verify(&c.repo,&c.path,&data,&verdict)?;
    let evidence=read("evidence.json")?;
    if data["observation_sha256"]!=sha256_hex_bytes(&evidence){return Err("private evidence changed, run step check".into())}
    let write=|path:&Path,b:&[u8]|->Result<(),String>{
        use std::io::Write;
        fs::OpenOptions::new().write(true).create_new(true).open(path)
            .and_then(|mut f|f.write_all(b)).map_err(|e|e.to_string())
    };
    write(&e,&evidence)?;
    write(&v,&verdict)
}
