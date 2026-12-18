from pathlib import Path
import os,shutil
a=Path(os.environ['A'])
def edit(file,old,new):
    p=a/(file+'.rs')
    t=p.read_text()
    assert t.count(old)==1,(file,old)
    p.write_text(t.replace(old,new))
for name in ['observation','invocation','selection']:
    shutil.copyfile(a/(name+'.rs'),a/(name+'.before'))
edit('observation','pub invocation: bool,','pub invocation: bool,\n    pub reviewed: Option<String>,')
edit('observation','return super::invocation::validate(rule,&v["run"],&item["observation"],&expected);','''let files=super::invocation::inputs(rule,self,repo,tree)?;
                if let Some(policy)=&self.reviewed {
                    super::invocation::current(&d.language,policy,&v["base"])?;
                }
                return super::invocation::validate(rule,&v["run"],&item["observation"],&expected,self,&files);''')
edit('selection','    let mut plan = None;', '''    if std::path::Path::new("/kit/review.json").is_file() {
        crate::step::invocation::review(c)?;
    }
    let mut plan = None;''')
edit('selection','''        if c.declaration.observation_v1.as_ref().unwrap().invocation {
            crate::step::invocation::review(c)?;
        }''','')
edit('selection','    let Ok(id)=std::env::var("ULS_REPAIR_OF") else{return Ok(None)};', '''    if o.reviewed.is_none() {return Err("missing current policy".into())}
    let parents=revisions::commit_object(&c.repo,&c.revisions.step)?;
    let parent_ids:Vec<&str>=std::str::from_utf8(&parents).map_err(|e|e.to_string())?
        .lines().take_while(|line|!line.is_empty()).filter_map(|line|line.strip_prefix("parent ")).collect();
    let [parent]=parent_ids.as_slice() else{return Err("need one fault parent".into())};
    let op=o.worker.as_ref().and_then(|r|r["op"].as_str()).ok_or("missing operation")?;
    let tree=crate::step::trees::tree(&c.repo,parent)?;
    if tree.get(op)==c.base_tree.get(op){return Ok(None)}
    let mut ids=Vec::new();
    for file in std::fs::read_dir(directory(&c.repo,&c.path)?).map_err(|e|e.to_string())? {
        let path=file.map_err(|e|e.to_string())?.path();
        let Some(id)=path.file_stem().and_then(|v|v.to_str()) else{continue};
        if path.extension().and_then(|v|v.to_str())!=Some("json") || id.len()!=64 {continue}
        let bytes=std::fs::read(&path).map_err(|e|e.to_string())?;
        let item:Expected=serde_json::from_slice(&bytes).map_err(|e|e.to_string())?;
        if item.candidate.as_deref()==Some(*parent) && matches!(item.status,Status::Refused{..}) && item.handoff.is_some(){
            ids.push(id.to_owned());
        }
    }
    let [id]=ids.as_slice() else{return Err("need exactly one local counterexample for parent".into())};''')
edit('selection','let proof=saved(&c.repo,&c.path,&id)?;', '''let proof=saved(&c.repo,&c.path,id)?;
    if proof["candidate"]!=*parent {return Err("different fault parent".into())}''')
edit('invocation','    doc["base"]=Value::Null;', '''    let policy=doc["observation_v1"]["reviewed"].as_str().ok_or("missing review")?;
    current(&d.language,policy,&json!(c.revisions.base))?;
    require(c.step_tree.keys().all(|p|c.base_tree.contains_key(p) || p==&c.path),"extra input")?;''')
edit('invocation','let mut doc=parse','let doc=parse')
edit('invocation','pub fn validate(rule:&Value,run:&Value,obs:&Value,expected:&str)->Result<(),String>{', '''pub fn current(language:&str,policy:&str,base:&Value)->Result<(),String>{
    let pins=parse(&read(Path::new("/kit/review.json"))?)?;
    let doc=&pins[language]["doc"];
    require(doc["base"]==*base && doc["observation_v1"]["reviewed"]==policy,"inactive policy or revision")
}

pub fn inputs(rule:&Value,o:&Contract,repo:&Path,tree:&super::trees::Tree)->Result<Value,String>{
    let mut files=rule["files"].clone();
    if o.reviewed.is_some(){
        let op=rule["op"].as_str().ok_or("missing op")?;
        files[op]=json!(sha(&super::revisions::blob(repo,tree.get(op).ok_or("missing source")?)?));
    }
    Ok(files)
}

pub fn validate(rule:&Value,run:&Value,obs:&Value,expected:&str,o:&Contract,files:&Value)->Result<(),String>{
    require(obs["policy"]==json!(o.reviewed),"wrong policy")?;''')
edit('invocation','e["files"]==rule["files"]','e["files"]==if side=="base"{&rule["files"]}else{files}.clone()')
edit('invocation','    let mut obs=json!','''    let files=inputs(rule,contract,&c.repo,&c.step_tree)?;
    let mut obs=json!''')
edit('invocation','"repair":v.repair','"repair":v.repair,"policy":contract.reviewed')
edit('invocation','r["source_files_sha256"][op]==rule["files"][op]','r["source_files_sha256"][op]==(if side=="base"{&rule["files"]}else{&files})[op]')
edit('invocation','validate(rule,&json!(v.run),&obs,&expected);','validate(rule,&json!(v.run),&obs,&expected,contract,&files);')
edit('invocation','e["files"]==if side=="base"{&rule["files"]}else{files}.clone()','&e["files"]==(if side=="base"{&rule["files"]}else{files})')
