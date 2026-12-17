
fn operation(k:&str)->bool {
    matches!(k,"function_definition"|"function_declaration"|"method_declaration"|
        "method_definition"|"function_item"|"generator_function_declaration"|"method_signature")
}
fn site_name(n:&tree::SgNode<'_>)->String {
    n.field("name").map(|v|v.text().into_owned()).unwrap_or_default()
}
fn line_lead(n:&tree::SgNode<'_>,name:&str)->bool {
    let Some(callee)=n.field("function").or_else(||n.field("name")) else {return false;};
    callee.text().rsplit(['.',':']).next()==Some(name)
}
fn test_signal(nodes:&[tree::SgNode<'_>])->bool {
    nodes.iter().any(|n|match n.kind().as_ref(){
        "function_definition"=>site_name(n).starts_with("test_"),
        "marker_annotation"|"annotation"=>n.text().starts_with("@Test"),
        "attribute_item"=>n.text().starts_with("#[test]"),
        "call_expression"=>["test","it","describe"].iter().any(|s|line_lead(n,s)),
        _=>false
    })
}
fn placement(text:&str,lang:&str,body:&tree::SgNode<'_>,marker:&str)->Result<Value,String>{
    let mut at=body.range().start;
    let code=if lang=="python" {
        let stmts=tree::named_children(body,&[]);
        let Some(mut item)=stmts.first() else { return Err("empty body".into()); };
        if item.kind()=="expression_statement" && item.children().any(|n|n.kind()=="string") {
            item=stmts.get(1).ok_or("only a docstring")?;
        }
        at=item.range().start;
        let indent=text[..at].rsplit('\n').next().unwrap();
        if !indent.trim().is_empty() || text.contains("__import__ =") {return Err("unsafe Python entry".into());}
        format!("__import__('sys').stderr.write('{marker}\\n')\n{indent}")
    } else {
        if !body.text().starts_with('{') {return Err("unsupported body".into());}
        at+=1;
        match lang {
            "rust"=>format!("::std::eprintln!(\"{marker}\");"),
            "java"=>format!("java.lang.System.err.println(\"{marker}\");"),
            _=>format!("console.error('{marker}');"),
        }
    };
    let mut after=text.to_string();
    after.insert_str(at,&code);
    tree::parse_clean("entry",&after,lang)?;
    Ok(json!({"offset":at,"insert":code,"after":digest(after.as_bytes()),"marker":marker}))
}

pub(in crate::cli_deconvolute) fn leads(root:&Path,lang:&str,name:&str,review:Option<&str>)->Result<Value,String>{
    let ext=match lang {"javascript"=>"js","typescript"=>"ts","java"=>"java","rust"=>"rs","python"=>"py",
        _=>return Err("unsupported language".into())};
    let mut files=BTreeMap::new();
    let mut paths=Vec::new();
    let mut scope=Vec::new();
    let mut tests=Vec::new();
    let mut decls=Vec::new();
    let mut links=Vec::new();
    let mut hits=Vec::new();
    let mut effects=Vec::new();
    let mut leads=Vec::new();
    let mut opaque=Vec::new();
    let mut edit=None;
    listing(root,0,&mut paths)?;
    paths.sort();
    for path in paths {
        let file=path.strip_prefix(root).unwrap().to_str().ok_or("file name")?;
        let bytes=fs::read(&path).map_err(|e|e.to_string())?;
        if bytes.len()>1048576 {return Err(format!("oversize: {file}"));}
        let hash=digest(&bytes);
        files.insert(file.to_owned(),hash.clone());
        let suffix=path.extension().and_then(|s|s.to_str()).unwrap_or("");
        if suffix!=ext && !(lang=="javascript" && (matches!(suffix,"mjs"|"cjs")
            || (suffix.is_empty() && bytes.starts_with(b"#!/usr/bin/env node")))) {continue;}
        let text=std::str::from_utf8(&bytes).map_err(|e|e.to_string())?;
        let parsed=tree::parse_clean(file,text,lang)?;
        let nodes=tree::walk(&parsed.root());
        if nodes.len()>100000 {return Err(format!("node limit: {file}"));}
        let test=test_signal(&nodes);
        if test {tests.push(file.to_owned());}
        if !test || nodes.iter().any(|n|operation(&n.kind()) && site_name(n)==name) {
            scope.push(file.to_owned());
        }
        for n in nodes {
            let k=n.kind();
            let pos=tree::position(&n);
            if operation(&k) && site_name(&n)==name {
                let Some(body)=n.field("body") else {opaque.push(json!([file,pos,"signature"]));continue;};
                decls.push(json!([file,pos,hash]));
                let marker=format!("ULS-{}-{}-{}",&hash[..16],pos.0,pos.1);
                match placement(text,lang,&body,&marker) {
                    Ok(v)=>edit=Some(v),
                    Err(e)=>opaque.push(json!([file,pos,e])),
                }
                for inner in tree::walk(&body) {
                    if matches!(inner.kind().as_ref(),"assignment"|"augmented_assignment"|"assignment_expression"|
                        "compound_assignment_expr"|"update_expression"|"augmented_assignment_expression"|
                        "call"|"call_expression"|"method_invocation"|"delete_statement"|"throw_statement"|
                        "raise_statement"|"return_statement"|"macro_invocation") {
                        effects.push(json!([file,tree::position(&inner),inner.kind(),inner.text().chars().take(140).collect::<String>()]));
                    }
                }
            }
            if matches!(k.as_ref(),"import_statement"|"import_from_statement"|"import_declaration"|
                "use_declaration"|"export_statement"|"mod_item"|"hash_bang_line") {
                links.push(json!([file,pos,n.text().chars().take(160).collect::<String>()]));
            }
            if matches!(k.as_ref(),"call"|"call_expression"|"method_invocation") && line_lead(&n,name) {
                hits.push(json!([file,pos,n.text().chars().take(120).collect::<String>()]));
                if test {leads.push(file.to_owned());}
            }
            if k=="macro_invocation" && n.text().split(|c:char| !c.is_alphanumeric() && c!='_').any(|w|w==name){
                opaque.push(json!([file,pos,"macro token only"]));
            }
        }
    }
    leads.sort();leads.dedup();
    let pack=embedded(lang).map_err(|e|e.to_string())?.digest;
    let snapshot=digest(json!([lang,name,pack,files]).to_string().as_bytes());
    if review.is_some_and(|r| r!=snapshot){return Err("stale input".into());}
    let status=match decls.len(){0=>"absent",1 if leads.is_empty()=>"no direct test",
        1 if edit.is_some()=>"candidate",1=>"no placement",_=>"ambiguous"};
    if status!="candidate" {edit=None;}
    Ok(json!({"snapshot":snapshot,"lang":lang,"pack":pack,"files":files,"query":name,
        "declarations":decls,"scope":scope,"tests":tests,"leads":leads,"hits":hits,"effects":effects,
        "links":links,"gaps":opaque,"entry":edit,"status":status,"complete":false}))
}
