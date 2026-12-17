// Closed-world checks on the reviewed isolated worker roles.
fn crossing(file:&str,role:&str,nodes:&[SgNode<'_>])->Result<Value,String>{
    let gap=||format!("{file}:1: binding gap: unreviewed launcher scope");
    let mut declarations=Vec::new();
    for n in nodes {
        if n.kind()=="identifier" && n.text()=="process" {
            if !n.parent().is_some_and(|p|p.kind()=="member_expression" &&
                field(&p,"object")=="process" && matches!(field(&p,"property").as_str(),"argv"|"exit")){
                return Err(gap());
            }
        }
        if n.kind()=="variable_declarator" {
            let name=field(n,"name");
            let value=field(n,"value");
            let ancestors=tree::ancestors(n);
            let case=ancestors.iter().find(|p| p.kind()=="switch_case");
            if name=="args" && case.is_none() && value=="process.argv.slice(2)" {
                declarations.push((name,n.range()));
            } else if case.is_some_and(|c|field(c,"value")=="'v5'")
                && matches!(name.as_str(),"name"|"namespace") && value.starts_with("args.shift()") {
                declarations.push((name,n.range()));
            }
        }
    }
    let names:Vec<_>=declarations.iter().map(|x|x.0.as_str()).collect();
    if role=="handler" {
        if names!=["args","name","namespace"] {return Err(gap());}
        let calls:Vec<_>=nodes.iter().filter(|n|n.kind()=="call_expression" && field(n,"function")=="v5").collect();
        if calls.len()!=1 || calls[0].range().start<=declarations[2].1.end
            || !tree::ancestors(calls[0]).iter().any(|c|c.kind()=="switch_case" && field(c,"value")=="'v5'") {
            return Err(gap());
        }
    } else if !names.is_empty() {return Err(gap());}
    Ok(json!({"basis":"reviewed Node entry and v5 declarations","declarations":declarations}))
}

fn validate_set(rows:&BTreeMap<String,Value>)->Result<(),String>{
    let mut roles:Vec<_>=rows.values().filter_map(|r|r["role"].as_str()).collect();
    roles.sort();
    match roles.as_slice() {
        ["bytes","rng","uuid-test"]|["bin","handler"]|["encoding","stream","stream-test"]|
        ["reader","reader-test"]|["bits","bits-test","mode"]=>Ok(()),
        _=>Err("missing or competing observer role".into())
    }
}

fn provider(root:&Path,file:&str,source:&str,lang:&str,role:&str,row:&Value)->Result<Value,String>{
    let c:Value=serde_json::from_str(include_str!("contracts.json")).unwrap();
    let gap=|why:&str|format!("{file}:1: binding gap: {why}");
    let rule=c["templates"][role].as_array().and_then(|a|a.iter().find(|r|r["path"]==file))
        .ok_or_else(||gap("unreviewed role path"))?;
    let name=row["binding"]["name"].as_str().unwrap_or("");
    let mut expected:Vec<_>=rule["edits"].as_array().ok_or("template missing")?.iter()
        .map(|v|v.as_str().unwrap_or("").replace("@local@",name)).collect();
    let mut actual:Vec<_>=row["edits"].as_array().ok_or("edits missing")?.iter()
        .map(|e|e[1].as_str().unwrap_or("").to_string()).collect();
    expected.sort();
    actual.sort();
    if expected!=actual {return Err(gap("unreviewed generated expression"));}
    let words=|word:&str|source.split(|ch:char|!ch.is_alphanumeric() && ch!='_' && ch!='$').any(|w|w==word);
    let helper=match role {
        "bytes"|"uuid-test"|"rng"|"bin"|"handler" if lang=="javascript"=>{
            if words("__uls") || source.contains("\\u") || words("eval") {
                return Err(gap("ambiguous or missing __uls"));
            }
            "loader.mjs"
        }
        "stream"|"stream-test"|"encoding" if lang=="python"=>{
            if role=="stream" {
                let r=&row["binding"]["scope"];
                let start=r["start"].as_u64().ok_or("load scope")? as usize;
                let end=r["end"].as_u64().ok_or("load scope")? as usize;
                let mut outer=source.as_bytes().to_vec();
                outer.drain(start..end);
                if digest(&outer)!=c["outer"] {return Err(gap("module or caller dependency changed"));}
            }
            if ["_uls","__import__","repr","type"].contains(&name) || words("_uls") {
                return Err(gap("shadowed Python observer"));
            }
            "native_events.py"
        }
        "reader"|"reader-test" if lang=="java"=>{
            if words("Witness") || source.contains("\\u") ||
                root.join("src/main/java/org/apache/commons/csv/Witness.java").exists() ||
                root.join("src/test/java/org/apache/commons/csv/Witness.java").exists() {
                return Err(gap("shadowed Witness"));
            }
            "compiled.py"
        }
        "bits"|"bits-test"|"mode" if lang=="rust"=>{
            let library=fs::read(root.join("src/lib.rs")).map_err(|_|gap("missing crate root"))?;
            if digest(&library)!=c["root"] || words("format") || source.contains("macro_rules!")
                || source.contains("::*") || source.contains("#[macro_use]") {
                return Err(gap("crate provider or macro scope changed"));
            }
            "compiled.py"
        }
        _=>return Err(gap("grammar or provider"))
    };
    let path=Path::new("/kit").join(helper);
    let bytes=fs::read(&path).map_err(|_|gap(&format!("missing provider {helper}")))?;
    let hash=digest(&bytes);
    if hash!=c["providers"][helper] {return Err(gap(&format!("changed provider {helper}")));}
    Ok(json!({"file":helper,"sha256":hash,"contract":digest(include_bytes!("contracts.json"))}))
}
