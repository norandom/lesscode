
// The narrow proposal uses syntax locations. No type checker or project runtime.
fn container(root:&Path,lang:&str,selection:&Value)->Result<Value,String>{
    let decl=&selection["declarations"][0];
    let path=decl[0].as_str().ok_or("no path")?;
    let text=fs::read_to_string(root.join(path)).map_err(|e|e.to_string())?;
    if digest(text.as_bytes())!=decl[2]{return Err("changed declaration".into());}
    let parsed=tree::parse_clean(path,&text,lang)?;
    let line=decl[1][0].as_u64().ok_or("no span")? as usize;
    let mut result=Value::Null;
    for n in tree::walk(&parsed.root()){
        let kind=n.kind();
        if !matches!(kind.as_ref(),"class_definition"|"class_declaration"|"impl_item"|"class"){continue;}
        let (first,_,last,_)=tree::position(&n);
        if first>line || last<line{continue;}
        let field=if kind=="impl_item"{"type"}else{"name"};
        let Some(id)=n.field(field) else{continue};
        let raw=id.text();
        let name=raw.split('<').next().unwrap().trim();
        if simple(name){result=json!({"name":name,"file":path,"span":tree::position(&n)});}
    }
    Ok(result)
}

fn constructor(lang:&str,rhs:&str)->Option<String>{
    let (head,_)=rhs.split_once('(')?;
    let stem=match lang{
        "python"=>head,
        "rust" if head.ends_with("::new")=>head.split("::").next()?,
        _=>head.strip_prefix("new ")?.split('<').next()?,
    };
    if !stem.split('.').all(simple){return None;}
    Some(stem.rsplit('.').next()?.into())
}

fn writes(lang:&str,text:&str)->Result<Vec<(usize,String,String)>,String>{
    let parsed=tree::parse_clean("test",text,lang)?;
    let mut out=Vec::new();
    for n in tree::walk(&parsed.root()){
        if !matches!(n.kind().as_ref(),"assignment"|"variable_declarator"|"let_declaration"|
            "assignment_expression"|"augmented_assignment"|"compound_assignment_expr"){continue;}
        let body=n.text();
        let Some((lhs,rhs))=body.split_once('=') else{continue;};
        let Some(id)=lhs.split(':').next().unwrap().split_whitespace().last() else{continue;};
        if simple(id){out.push((tree::position(&n).0,id.into(),rhs.trim().into()));}
    }
    if out.len()>4096{return Err("write limit".into());}
    Ok(out)
}

fn binding(root:&Path,lang:&str,name:&str,x:&Value,test:&str,text:&str)->Result<Value,String>{
    let owner=container(root,lang,x)?;
    let lines:Vec<_>=text.lines().map(str::trim).collect();
    let mut choices=Vec::new();
    let stores=writes(lang,text)?;
    let mut selected=Value::Null;
    let anchor=match lang{
        "python"=>"def test_", "java"=>"public void test", "rust"=>"fn test",
        "javascript"=>"test(", "typescript"=>"it(", _=>return Err("unsupported test".into())
    };
    for hit in x["hits"].as_array().unwrap().iter().filter(|h|h[0]==test){
        if choices.len()==256{return Err("hit limit".into());}
        let line=hit[1][0].as_u64().unwrap() as usize;
        let mut row=json!({"site":hit[1],"call":hit[2],"basis":"unresolved"});
        let candidate=lines[line-1].split_once(&format!(".{name}(")).map(|p|p.0);
        if let Some(id)=candidate.filter(|id|simple(id)){
            row["receiver"]=json!(id);
            let start=lines[..line-1].iter().rposition(|s|s.starts_with(anchor)).map(|i|i+1).unwrap_or(1);
            let mut origins:Vec<_>=stores.iter().filter(|(i,k,_)|*i>=start && *i<line && k==id).collect();
            if lang=="typescript"{
                let fixture=stores.iter().filter(|(i,k,r)|*i<start && k==id && r.starts_with("new ") &&
                    lines[..*i-1].iter().rev().take(3).any(|s|s.starts_with("beforeEach(")));
                origins.splice(0..0,fixture);
            }
            row["writes"]=json!(origins);
            let kinds:Vec<_>=origins.iter().map(|(_,_,rhs)|constructor(lang,rhs)).collect();
            row["constructors"]=json!(kinds);
            let relevant=kinds.iter().any(|k|k.as_deref().is_some_and(|s|owner["name"]==s));
            if relevant{
                row["basis"]=json!(if origins.len()==1{"constructor name"}else{"reassigned"});
                if selected.is_null(){selected=row.clone();}
            }else if kinds.len()==1 && kinds[0].is_some(){row["basis"]=json!("other constructor");}
        }
        choices.push(row);
    }
    Ok(json!({"owner":owner,"uses":choices,"selected":selected,"dispatch":"unverified"}))
}
