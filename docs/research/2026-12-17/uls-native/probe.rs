use super::*;
use std::collections::BTreeMap;
use tree::SgNode;

fn field(n: &SgNode<'_>, name: &str) -> String {
    n.field(name).map(|p| p.text().into_owned()).unwrap_or_default()
}

fn within(n: &SgNode<'_>, kind: &str) -> String {
    tree::ancestors(n).iter().find(|p| p.kind()==kind)
        .map(|p| field(p,"name")).unwrap_or_default()
}

fn generate(file:&str, text:&str, lang:&str, role:&str) -> Result<Value,String> {
    let parsed = tree::parse_clean(file,text,lang)?;
    let mut edits = Vec::<(usize,String)>::new();
    let mut tags = Vec::new();
    let nodes = tree::walk(&parsed.root());
    if nodes.len()>100000 { return Err(format!("{file}: traversal limit")); }
    for n in nodes {
        let span = n.range();
        let kind = n.kind();
        let name = field(&n,"name");
        let body = n.field("body").map(|v| v.range());
        let mut add = |pos:usize, code:&str| {
            tags.push(json!([pos,kind,tree::position(&n)]));
            edits.push((pos,code.to_owned()));
        };
        match (role,kind.as_ref()) {
            ("bytes","function_declaration") if body.is_some() => {
                let b=body.unwrap();
                let param = n.field("parameters").and_then(|p|p.children().find(|s|s.kind()=="identifier"))
                    .ok_or("missing options")?.text().into_owned();
                let state = format!("{param}.random[6],{param}.random[8]");
                add(b.start+1,&format!("__uls('v4',{state});try{{"));
                add(b.end-1,&format!("}}catch(e){{__uls('error',e.name,{state});throw e;}}"));
            }
            ("bytes","expression_statement") => {
                if let Some(target)=n.children().find(|p|p.kind()=="assignment_expression")
                        .and_then(|p|p.field("left")) {
                    if target.kind()=="subscript_expression" && matches!(field(&target,"index").as_str(),"6"|"8") {
                        let obj=target.field("object").ok_or("missing array")?;
                        if obj.kind()!="identifier" { return Err("unsupported write receiver".into()); }
                        let v=obj.text();
                        add(span.end,&format!("__uls('write',{v}[6],{v}[8]);"));
                    }
                }
            }
            ("rng","function_declaration") => add(body.ok_or("provider body")?.start+1,"__uls('rng');"),
            ("uuid-test","arrow_function") => {
                if let Some(b)=n.field("body").filter(|p|p.kind()=="statement_block") {
                    let var=tree::walk(&b).into_iter().find(|p|p.kind()=="variable_declarator"
                        && field(p,"value").starts_with("new Uint8Array(")).ok_or("missing buffer")?;
                    let arr=field(&var,"name");
                    let last=b.children().filter(|p|p.kind()=="expression_statement").last().ok_or("assertion")?;
                    add(b.range().start+1,&format!("__uls('test',{});",json!(file)));
                    add(last.range().start,&format!("__uls('end',{arr}[6],{arr}[8]);"));
                }
            }
            ("bin","hash_bang_line") => add(span.end,"\n__uls('start',process.argv.slice(2));"),
            ("handler","program") => add(0,"__uls('receive',process.argv.slice(2));\n"),
            ("handler","call_expression") if field(&n,"function")=="v5" => {
                let args=n.field("arguments").ok_or("missing arguments")?;
                let vars:Vec<_>=args.children().filter(|v|v.kind()=="identifier").map(|v|v.text().into_owned()).collect();
                if vars.len()!=2 { return Err("unsupported v5 arguments".into()); }
                let stmt=tree::ancestors(&n).into_iter().find(|s|s.kind()=="expression_statement").ok_or("call statement")?;
                add(stmt.range().start,&format!("__uls('call',{},args);",vars.join(",")));
            }
            ("stream","return_statement") if within(&n,"function_definition")=="load" =>
                add(span.start,"_uls('load-call',f.tell()); "),
            ("stream","expression_statement") if within(&n,"function_definition")=="loads"
                    && n.text().contains("want_bytes(") =>
                add(span.start,"_uls('loads',__import__('sys')._getframe(1).f_locals['f'].tell(),repr(s)); "),
            ("stream","raise_statement") if within(&n,"function_definition")=="loads" =>
                add(span.start,"_uls('error',type(last_exception).__name__); "),
            ("encoding","function_definition") if name=="want_bytes" => {
                let b=body.ok_or("missing body")?;
                let indent=text[..b.start].rsplit('\n').next().unwrap();
                add(b.start,&format!("_uls('want',__import__('sys')._getframe(1).f_code.co_name,repr(s))\n{indent}"));
            }
            ("stream-test","function_definition") if name.starts_with("test_") =>
                add(body.ok_or("test body")?.start,&format!("_uls('test','{name}'); ")),
            ("stream-test","assert_statement") =>
                add(span.start,"_uls('end',stream.tell()); "),
            ("reader","method_declaration") if name=="read" && field(&n,"parameters")!="()" =>
                add(body.ok_or("array read")?.start+1,"Witness.event(\"array\");"),
            ("reader","return_statement") if within(&n,"method_declaration")=="read"
                && n.text().contains("lastChar") =>
                add(span.start,"Witness.event(\"single \"+current+\" \"+position);"),
            ("reader-test","method_declaration") if n.text().contains("@Test") =>
                add(body.ok_or("JUnit body")?.start+1,&format!("Witness.identify(PositionTest.class);Witness.identify(ExtendedBufferedReader.class);Witness.identify(Lexer.class);Witness.event(\"test {name}\");")),
            ("reader-test","expression_statement") if n.text().starts_with("assertTrue(") =>
                add(span.end,"Witness.event(\"error \"+ex.getClass().getSimpleName()+\" \"+lexer.getCharacterPosition());"),
            ("mode","function_item") if name=="length_bits_count" =>
                add(body.ok_or("mode")?.start+1,"crate::witness(\"mode length_bits_count\".into());"),
            ("bits","function_item") if name=="push_alphanumeric_data" =>
                add(body.ok_or("entry")?.start+1,"crate::witness(format!(\"alphanumeric {} {}\",data.len(),self.len()));"),
            ("bits","if_expression") if within(&n,"function_item")=="push_number_checked"
                && n.text().contains("DataTooLong") =>
                add(n.field("consequence").ok_or("overflow branch")?.range().start+1,
                    "crate::witness(format!(\"overflow {} {} {}\",n,number,self.len()));"),
            ("bits-test","function_item") => add(body.ok_or("test entry")?.start+1,
                &format!("qrcode::witness(format!(\"exe {{}}\",std::env::current_exe().unwrap().display()));qrcode::witness(\"test {name}\".into());")),
            ("bits-test","expression_statement") if n.text().starts_with("assert_eq!") && n.text().contains("DataTooLong") =>
                add(span.end,"qrcode::witness(format!(\"error DataTooLong {}\",bits.len()));"),
            _ => {}
        }
    }
    let count=match role {
        "bytes"=>4,"stream"=>3,"encoding"|"rng"|"bin"|"mode"=>1,
        "handler"|"uuid-test"|"reader"|"reader-test"|"bits"|"bits-test"|"stream-test"=>2,
        _=>return Err(format!("unknown role {role}"))
    };
    if edits.len()!=count {return Err(format!("{file}: ambiguous or missing sites {} of {count}",edits.len()));}
    edits.sort_by_key(|e|std::cmp::Reverse(e.0));
    let mut changed=text.to_string();
    for (pos,code) in &edits {changed.insert_str(*pos,code);}
    tree::parse_clean(file,&changed,lang)?;
    Ok(json!({"edits":edits,"sites":tags,"before":digest(text.as_bytes()),"after":digest(changed.as_bytes()),"role":role}))
}

pub(in crate::cli_deconvolute) fn plan(root:&Path,request:&Path)->Result<Value,String>{
    let root=root.canonicalize().map_err(|e|e.to_string())?;
    let specs: BTreeMap<String,(String,String,String)> = serde_json::from_slice(
        &fs::read(request).map_err(|e|e.to_string())?).map_err(|e|e.to_string())?;
    if specs.is_empty() || specs.len()>32 {return Err("selection limit".into());}
    let mut results=BTreeMap::new();
    for (file,(lang,role,expected)) in specs {
        let path=inside(&root,&root.join(&file))?;
        let source=fs::read_to_string(path).map_err(|e|e.to_string())?;
        if source.len()>1048576 || digest(source.as_bytes())!=expected {return Err(format!("{file}: stale or oversized")); }
        let mut record=generate(&file,&source,&lang,&role)?;
        record["pack"]=json!(embedded(&lang).map_err(|e|e.to_string())?.digest);
        results.insert(file,record);
    }
    Ok(json!(results))
}
