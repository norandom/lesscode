fn pinned(role: &str, source: &str) -> bool {
    let pins: BTreeMap<String,Vec<String>> =
        serde_json::from_str(include_str!("pins.json")).unwrap();
    pins.get(role).is_some_and(|v| v.contains(&digest(source.as_bytes())))
}

fn binding(file:&str, text:&str, role:&str, all:&[SgNode<'_>]) -> Result<Value,String> {
    let (kind, function, basis) = match role {
        "bytes" => ("function_declaration","v4","direct const before both writes"),
        "stream" => ("function_definition","load","stream parameter at loads call"),
        "reader" => ("method_declaration","read","local initialized by super.read"),
        "bits" => ("function_item","push_alphanumeric_data","slice parameter at header"),
        _ => return if pinned(role,text) {
            Ok(json!({"basis":"reviewed auxiliary bytes"}))
        } else { Err(format!("{file}:1: binding gap: unreviewed auxiliary {role}")) }
    };
    let scopes:Vec<_> = all.iter().filter(|n| n.kind()==kind && field(n,"name")==function
        && (role!="reader" || field(n,"parameters")=="()")).collect();
    let [scope]=scopes.as_slice() else {
        return Err(format!("{file}:1: binding gap: ambiguous or missing {function}"));
    };
    let fail=|why:&str| format!("{file}:{}: binding gap in {function}: {why}",tree::position(scope).0);
    let body=scope.field("body").ok_or_else(||fail("body"))?;
    let params=scope.field("parameters").ok_or_else(||fail("parameters"))?;
    let nodes=tree::walk(scope);
    let count=|kind:&str| nodes.iter().filter(|n| n.kind()==kind).count();
    let direct=|n:&SgNode<'_>| n.parent().is_some_and(|p| p.range()==body.range());
    let mut uses=Vec::new();
    let mut context=Value::Null;
    let decl=match role {
        "bytes" => {
            if params.text()!="(options, buf, offset)" || count("function_declaration")!=1
                || count("arrow_function")+count("function_expression")+count("catch_clause")!=0
                || text.contains("__uls") || text.contains("eval(") {
                return Err(fail("ambiguous or missing parameter or helper"));
            }
            let declarations:Vec<_>=nodes.iter().filter(|n| n.kind()=="variable_declarator"
                && n.parent().is_some_and(|p| p.text().starts_with("const "))).collect();
            let [d]=declarations.as_slice() else { return Err(fail("missing or competing const")); };
            if !d.parent().is_some_and(|p|direct(&p)) || !field(d,"value").contains("options.random") {
                return Err(fail("array initializer or scope"));
            }
            let id=d.field("name").ok_or_else(||fail("array name"))?;
            if count("variable_declarator")!=2 ||
                nodes.iter().filter(|n|n.kind()=="variable_declarator" &&
                    field(n,"name")=="i" && field(n,"value")=="0").count()!=1 {
                return Err(fail("extra declaration or missing loop index"));
            }
            let mut indices=Vec::new();
            for a in nodes.iter().filter(|n| n.kind()=="assignment_expression") {
                let left=a.field("left").ok_or_else(||fail("assignment"))?;
                let index=field(&left,"index");
                if index=="6" || index=="8" {
                    let obj=left.field("object").ok_or_else(||fail("receiver"))?;
                    if obj.text()!=id.text() || obj.range().start<d.range().end
                        || !a.parent().is_some_and(|p|direct(&p)) {
                        return Err(fail("wrong or shadowed write receiver"));
                    }
                    indices.push(index);
                    uses.push(obj);
                }
            }
            indices.sort();
            if indices!=["6","8"] {return Err(fail("ambiguous or missing writes"));}
            context=json!({"parameters":params.range()});
            id
        }
        "stream" => {
            let callers:Vec<_>=all.iter().filter(|n| n.kind()=="function_definition"
                && field(n,"name")=="loads" && pinned("loads",&n.text())).collect();
            let [callee]=callers.as_slice() else {return Err(fail("unreviewed loads frame"));};
            if scope.parent().map(|p|p.range())!=callee.parent().map(|p|p.range())
                || count("function_definition")!=1 || count("assignment")+count("augmented_assignment")
                +count("named_expression")+count("lambda")!=0 || text.contains("_uls(")
                || tree::named_children(&body,&[]).len()!=2 { return Err(fail("frame or rebinding")); }
            let args=tree::named_children(&params,&[]);
            if args.len()!=3 || args[0].text()!="self" || args[1].kind()!="typed_parameter"
                || !args[1].text().ends_with(": t.IO[t.Any]") {return Err(fail("stream parameter"));}
            let id=args[1].children().find(|p|p.kind()=="identifier").ok_or_else(||fail("typed name"))?;
            let returns:Vec<_>=nodes.iter().filter(|n|n.kind()=="return_statement" && direct(n)).collect();
            if returns.len()!=1 || !returns[0].text().starts_with(&format!("return self.loads({}.",id.text()))
                || count("call")!=2 {return Err(fail("wrong stream receiver")); }
            let reads:Vec<_>=nodes.iter().filter(|n|n.kind()=="attribute"
                && matches!(field(n,"attribute").as_str(),"read"|"getvalue")).collect();
            let [read]=reads.as_slice() else {return Err(fail("missing read"));};
            uses.push(read.field("object").ok_or_else(||fail("read object"))?);
            context=json!({"callee":callee.range(),"frame":"load"});
            id
        }
        "reader" => {
            let fields:Vec<_>=all.iter().filter(|n|n.kind()=="field_declaration"
                && n.text()=="private long position;").collect();
            if fields.len()!=1 || fields[0].parent().map(|p|p.range())!=scope.parent().map(|p|p.range())
                || count("variable_declarator")!=1 || count("class_declaration")!=0
                || count("lambda_expression")!=0 {return Err(fail("position field or competing local"));}
            let d=nodes.iter().find(|n|n.kind()=="variable_declarator"
                && field(n,"value")=="super.read()" && n.parent().is_some_and(|p|direct(&p)
                    && p.text().starts_with("final int "))).ok_or_else(||fail("missing read declaration"))?;
            let id=d.field("name").ok_or_else(||fail("read name"))?;
            let stores:Vec<_>=nodes.iter().filter(|n|n.kind()=="assignment_expression"
                && field(n,"left")=="lastChar").collect();
            let [store]=stores.as_slice() else {return Err(fail("ambiguous store"));};
            if !store.parent().is_some_and(|p|direct(&p)) || !nodes.iter().any(|n|
                n.kind()=="return_statement" && direct(n) && n.range().start>store.range().end
                && n.text()=="return lastChar;") {return Err(fail("read order"));}
            uses.push(store.field("right").ok_or_else(||fail("store value"))?);
            context=json!({"field":fields[0].range()});
            id
        }
        _ => {
            if !all.iter().any(|n| n.kind()=="function_item" && field(n,"name")=="push_number_checked"
                && pinned("checked",&n.text())) || count("let_declaration")!=2
                || count("function_item")!=1 || count("macro_invocation")!=0 {
                return Err(fail("overflow scope or competing binding"));
            }
            let args=tree::named_children(&params,&[]);
            if args.len()!=2 || args[0].text()!="&mut self" || field(&args[1],"type")!="&[u8]" {
                return Err(fail("slice parameter"));
            }
            let id=args[1].field("pattern").ok_or_else(||fail("parameter pattern"))?;
            for method in ["len","chunks"] {
                let calls:Vec<_>=nodes.iter().filter(|n|n.kind()=="field_expression" &&
                    field(n,"field")==method && (method!="len" ||
                    n.range().start < body.range().start+body.text().find(';').unwrap_or(0))).collect();
                let [call]=calls.as_slice() else {return Err(fail("ambiguous slice use"));};
                uses.push(call.field("value").ok_or_else(||fail("slice receiver"))?);
            }
            if !body.text().trim_start_matches('{').trim_start().starts_with(
                &format!("self.push_header(Mode::Alphanumeric, {}.len())?;",id.text())) {
                return Err(fail("header order"));
            }
            id
        }
    };
    let name=decl.text().into_owned();
    if decl.kind()!="identifier" || !name.bytes().all(|c|c.is_ascii_alphanumeric() || c==b'_')
        || uses.iter().any(|u|u.kind()!="identifier" || u.text()!=name || u.range().start<decl.range().end) {
        return Err(fail("declaration and use disagree"));
    }
    Ok(json!({"basis":basis,"name":name,"declaration":decl.range(),"location":tree::position(&decl),
        "scope":scope.range(),"uses":uses.iter().map(|u|u.range()).collect::<Vec<_>>(),"context":context}))
}
