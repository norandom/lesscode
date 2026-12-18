
fn between<'a>(s:&'a str,left:&str,right:&str)->Option<&'a str>{
    Some(s.split_once(left)?.1.split_once(right)?.0.trim())
}

fn simple(s:&str)->bool{
    !s.is_empty() && s.bytes().all(|c|c.is_ascii_alphanumeric() || c==b'_')
}

// Keep a terminal read in its own copy. It can consume the receiver.
fn observation<'a>(lang:&str,receiver:&str,line:&'a str)->Option<&'a str>{
    let value=match lang {
        "python"=>between(line,".assertEqual(",",")?,
        "javascript"=>between(line,".is(",",")?,
        "typescript"=>between(line,"expect(",").equals(")?,
        "java"=>between(line.split_once("assertEquals(")?.1,",",");")?,
        "rust"=>between(line,"assert_eq!(",",")?,
        _=>return None,
    };
    let member=value.strip_prefix(receiver).and_then(|v|v.strip_prefix('.'));
    let supported=match member{
        Some(m)=>simple(m.trim_end_matches("()")),
        None=>value==format!("&{receiver}") || value==format!("next({receiver})"),
    };
    supported.then_some(value)
}

fn setup(lang:&str,receiver:&str,lines:&[&str])->Result<(String,String),String>{
    let anchor=match lang{
        "python"=>"def test_", "java"=>"public void test", "rust"=>"fn test",
        "javascript"=>"test(", "typescript"=>"it(", _=>return Err("unsupported test".into())
    };
    let i=lines.iter().rposition(|s|s.starts_with(anchor)).ok_or("test header")?;
    let owner=lines[..i].iter().rev().find_map(|s|between(s,"class ","(")).unwrap_or("");
    let mut body=Vec::new();
    if lang=="typescript"{
        let prefix=format!("{receiver} = new ");
        let init=lines[..i].iter().find(|s|s.starts_with(&prefix)).ok_or("missing fixture")?;
        body.push(format!("let {receiver}: any = {}",
            init.split_once(" = ").ok_or("fixture")?.1));
    }
    for &line in &lines[i+1..]{
        if line.is_empty() || line.starts_with("//") || line.starts_with("use ") {continue;}
        if lang=="typescript"{
            if line=="function() {" || line.starts_with("expect("){continue;}
            if let Some(helper)=line.strip_suffix("();").filter(|h|simple(h)){
                let head=format!("function {helper}() {{");
                let j=lines[..i].iter().rposition(|s|*s==head).ok_or("setup helper")?;
                for &stmt in lines[j+1..i].iter().take_while(|s|**s!="}"){
                    if !stmt.starts_with(&format!("{receiver}.")){return Err("complex setup".into());}
                    body.push(stmt.to_owned());
                }
                continue;
            }
        }
        if line.starts_with("assertEquals("){continue;}
        if line.contains('{') || line.contains('}') || line.starts_with('#'){return Err("nonlinear setup".into());}
        body.push(line.to_owned());
    }
    if body.is_empty() || body.len()>20 {return Err("setup bounds".into());}
    Ok((body.join("\n    "),owner.into()))
}

fn variants(lang:&str,setup:&str,call:&str,receiver:&str)->Vec<(String,String,usize)>{
    let mut cases=vec![(setup.to_string(),call.to_string(),1),(setup.into(),call.into(),2)];
    let arg=call.split_once('(').unwrap().1.strip_suffix(')').unwrap();
    let mut changes=Vec::new();
    if arg.parse::<i32>().is_ok(){
        changes.extend(["0","1","-1"]);
    } else if lang=="java"{
        changes.extend(["null","\"\""]);
    } else if lang=="rust"{
        changes.push("\"\"");
    } else if lang=="javascript" || lang=="typescript"{
        changes.extend(["''","0","null"]);
    }
    for v in changes{
        if arg.is_empty(){
            if let Some(start)=setup.find(&format!("{receiver}.")){
                if let Some(a)=between(&setup[start..],"(",")").filter(|a|!a.is_empty()){
                    let changed=setup.replacen(&format!("({a})"),&format!("({v})"),1);
                    cases.push((changed,call.into(),1));
                }
            }
        } else if arg!=v{
            cases.push((setup.into(),format!("{}({v})",call.split_once('(').unwrap().0),1));
        }
    }
    cases
}

fn render(lang:&str,owner:&str,cases:&[(String,String,usize)],read:&str)->String{
    let mut text=match lang{
        "python"=>format!("\n\ndef test_{owner}_amplified():\n    __uls = []\n"),
        "rust"=>"\n#[test]\nfn amplified() {\nlet mut __uls = ::std::vec![];\n".into(),
        "java"=>"\nclass AmplifiedTest { @Test public <E> void amplified(){ String __uls = \"\";\n".into(),
        "typescript"=>"\nit('amplified',()=>{let __uls = '';\n".into(),
        _=>"\ntest('amplified',()=>{let __uls = '';\n".into(),
    };
    for (setup,call,n) in cases{
        if lang=="python"{
            text+=&format!("    {setup}\n");
            for _ in 0..*n{text+=&format!("    {call}\n");}
            text+=&format!("    __uls.append(repr({read}))\n");
        }else{
            text+=&format!("{{\n    {setup}\n");
            match lang {
                "rust"=>{
                    for _ in 0..*n{text+=&format!("let __out = {call};\n");}
                    text+=&format!("__uls.push(::std::format!(\"{{:?}}/{{:?}}\",__out,{read}));\n");
                }
                "java"=>{
                    text+="try {";
                    for _ in 0..*n{text+=&format!("{call};");}
                    text+="__uls+=\"ok/\";}catch(java.lang.RuntimeException __err){__uls+=__err.getClass().getName()+\"/\";}";
                    text+=&format!("__uls+=java.lang.String.valueOf({read})+\"|\";\n");
                }
                _=>{
                    for _ in 0..*n{text+=&format!("{call};\n");}
                    text+=&format!("const __read={read}; __uls+=globalThis.JSON.stringify([typeof __read,__read])+'|';\n");
                }
            }
            text+="}\n";
        }
    }
    text+=match lang{
        "python"=>"    __uls = repr(__uls)\n    print('AMP>' + __uls + '<END')\n    #VERIFY\n",
        "java"=>"java.lang.System.out.println(\"AMP>\"+__uls+\"<END\");\n//VERIFY\n}}\n",
        "rust"=>"let __uls=__uls.join(\"|\"); ::std::println!(\"AMP>{}<END\",__uls);\n//VERIFY\n}\n",
        _=>"globalThis.console.log('AMP>'+__uls+'<END');\n//VERIFY\n});\n",
    };
    text
}

pub(in crate::cli_deconvolute) fn amplify(root:&Path,lang:&str,name:&str,review:Option<&str>)->Result<Value,String>{
    let x=leads(root,lang,name,review)?;
    let gap=|why:&str,site:Value|Ok(json!({"gap":why,"site":site,"snapshot":x["snapshot"],"complete":false}));
    if x["status"]!="candidate" || x["leads"].as_array().unwrap().len()!=1{
        return gap(x["status"].as_str().unwrap(),x["declarations"].clone());
    }
    let test=x["leads"][0].as_str().unwrap();
    let text=fs::read_to_string(root.join(test)).map_err(|e|e.to_string())?;
    if x["files"][test]!=digest(text.as_bytes()){return Err("changed test".into());}
    let hit=x["hits"].as_array().unwrap().iter().find(|h|h[0]==test).ok_or("missing hit")?;
    let line=hit[1][0].as_u64().unwrap() as usize;
    let site=json!([test,line]);
    let lines:Vec<_>=text.lines().map(str::trim).collect();
    let guard=match lang{
        "python"=>vec!["print =","repr =","def print(","def repr("],
        "java"=>vec!["java =","class java","class AmplifiedTest"],
        "rust"=>vec!["extern crate","fn amplified("],
        _=>vec!["globalThis","const test =","const it ="],
    };
    for (i,s) in lines.iter().enumerate(){
        if s.contains("__uls") || s.contains("AMP>") || s.contains("__read") || guard.iter().any(|g|s.contains(g)){
            return gap("observer collision",json!([test,i+1]));
        }
    }
    let Some((receiver,rest))=lines[line-1].split_once(&format!(".{name}(")) else{return gap("call",site)};
    if !simple(receiver){return gap("receiver",site);}
    let Some(arg)=rest.strip_suffix(").unwrap();").or_else(||rest.strip_suffix(");")).or_else(||rest.strip_suffix(')'))
        else{return gap("call shape",site)};
    if arg.contains(','){return gap("arguments",site);}
    let call=format!("{receiver}.{name}({arg})");
    let Some((i,read))=lines.iter().enumerate().skip(line).take(4)
        .take_while(|(_,s)|!s.starts_with('}'))
        .find_map(|(i,s)|observation(lang,receiver,s).map(|a|(i,a))) else{return gap("no terminal read",site)};
    let (setup,owner)=match setup(lang,receiver,&lines[..line-1]){
        Ok(v)=>v,Err(why)=>return gap(&why,site),
    };
    let cases=variants(lang,&setup,&call,receiver);
    let code=render(lang,&owner,&cases,read);
    if cases.len()>8 || code.len()>32768{return gap("bounds",site);}
    if tree::parse_clean(test,&format!("{text}{code}"),lang).is_err(){return gap("generated syntax",site);}
    let check=match lang{
        "python"=>"assert __uls == EXPECTED",
        "java"=>"if (!__uls.equals(EXPECTED)) throw new java.lang.AssertionError();",
        "rust"=>"::std::assert_eq!(__uls,EXPECTED);",
        _=>"if (__uls !== EXPECTED) throw new globalThis.Error('observation changed');",
    };
    Ok(json!({"snapshot":x["snapshot"],"site":site,"receiver":receiver,"read":read,"read_line":i+1,
        "cases":cases,"code":code,"check":check,"complete":false}))
}
