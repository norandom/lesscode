//! B feasibility only. Closed corpus and reviewed observer expressions.
use super::{BatchOutput, RunArgs, RunConfig, sha256_hex_bytes as digest};
use serde_json::{json, Value as V};
use std::path::Path;
use std::fs;

fn need(ok: bool, why: &str) -> Result<(), String> {
    ok.then_some(()).ok_or_else(|| why.to_owned())
}
fn read(path: impl AsRef<Path>) -> Result<String, String> {
    fs::read_to_string(path).map_err(|e| e.to_string())
}
fn parse(s:&str)->Result<V,String> {
    serde_json::from_str(s).map_err(|e|e.to_string())
}
fn sha(p: impl AsRef<Path>)->Result<String,String> {
    Ok(digest(&fs::read(p).map_err(|e|e.to_string())?))
}
fn tools(oracle:&V)->Result<(),String> {
    for (name,expected) in oracle["tools"].as_object().ok_or("adapter identities")? {
        need(expected==&sha(Path::new("/trial").join(name))?,"adapter changed")?;
    }
    Ok(())
}

pub fn before(c:&RunConfig,a:&RunArgs)->Result<V,String> {
    let py=c.language=="python";
    let (lang,source,other,test,method,entry)=if py {
        ("py","more_itertools/more.py","more_itertools/namesake.py","tests/test_more.py","relative_seek","def relative_seek(self, count):")
    } else {
        ("js","index.js","namesake.js","test.js","enqueue","enqueue(value) {")
    };
    let root=&c.source_root;
    let code=read(root.join(test))?;
    let dual=code.contains("ALTERNATE");
    let ticket=c.test.last().ok_or("ticket")?;
    need(c.test==["python","/trial/probe.py",lang,ticket] && a.no_reuse && a.only==[1],"reviewed command")?;
    need(a.out==Path::new("/trial/raw").join(ticket).join("receipt.json"),"attempt directory")?;
    let dir=a.out.parent().unwrap();
    need(!fs::read_dir(dir).map_err(|e|e.to_string())?.flatten().any(|e|e.path().extension().is_some_and(|x|x=="events")),"old worker")?;
    let oracle=parse(include_str!("/trial/oracle.json"))?;
    tools(&oracle)?;
    let expect=&oracle[lang][usize::from(dual)];
    let test_sha=digest(code.as_bytes());
    need(expect["test"]==test_sha && c.test_paths==[test],"reviewed caller")?;
    let evidence=if py {
        let p=read(root.join("more_itertools/__init__.py"))?;
        need(code.contains("import more_itertools as mi") && p.contains("from .more import *"),"package")?;
        need(if dual {
            code.contains("from more_itertools.namesake import seekable as alternate") &&
            code.contains("cls = alternate if os.environ['ALTERNATE'] == '1' else mi.seekable") &&
            code.contains("s = cls([0, 1, 2])")
        } else {code.contains("s = mi.seekable(iterable)")},"python receiver")?;
        json!({"via":"mi.seekable","exports":digest(p.as_bytes())})
    } else {
        let p=read(root.join("package.json"))?;
        need(parse(&p)?["type"]=="module" && code.contains("import Queue from './index.js'"),"ES module")?;
        need(if dual {
            code.contains("import Other from './namesake.js'") &&
            code.contains("new (process.env.ALTERNATE === '1' ? Other : Queue)()")
        } else {code.contains("const queue = new Queue();")},"JS receiver")?;
        json!({"via":"Queue","package":digest(p.as_bytes())})
    };
    let mut defs=Vec::new();
    for file in [source,other] {
        let text=read(root.join(file))?;
        let lines:Vec<_>=text.lines().enumerate().filter(|(_,l)|l.trim()==entry).map(|(i,_)|i+1).collect();
        need(lines.len()==1,"definition")?;
        defs.push(json!({"path":file,"line":lines[0],"digest":digest(text.as_bytes())}));
    }
    let choice=match (dual,c.env.get("ALTERNATE").map(String::as_str)) {
        (false,_) | (true,Some("0"))=>Some(0usize),
        (true,Some("1"))=>Some(1),
        _=>None,
    };
    if let Some(i)=choice {
        need(c.files==[defs[i]["path"].as_str().unwrap()],"conflicting receiver")?;
    }
    for n in expect["callers"].as_array().ok_or("missing callers")? {
        let site=code.lines().nth(n.as_u64().unwrap() as usize-1).ok_or("caller")?;
        need(site.contains(&format!(".{method}(")),"call shape")?;
    }
    Ok(json!({"ticket":ticket,"test":test,"language":lang,"dual":dual,"method":method,
        "definitions":defs,"choice":choice,"evidence":evidence,"test_sha":test_sha,
        "basis":if !dual {"other declaration is unimported"} else {"conditional import selected by declared environment"},
        "expected":expect,"tool_identities":oracle["tools"],"snapshot":c.expect_snapshot}))
}

fn frames(p:&V, rows:&[V], m:&V, target:&str, hash:&str, mutated:bool)->Result<V,String> {
    let py=p["language"]=="py";
    let wanted=json!([target,hash]);
    let test=json!([p["test"],p["test_sha"]]);
    let mut calls=Vec::new();
    let mut states=Vec::new();
    let first=rows.first().ok_or("empty events")?;
    for r in rows {
        need(r["attempt"]==m["attempt"] && r["pid"]==first["pid"] && r["threadId"]==first["threadId"],"mixed invocation")?;
    }
    if py {
        let suffix=if p["dual"]==true {"test_relative_seek"} else {"SeekableTest::test_relative_seek"};
        let last=rows.last().unwrap();
        need(first["kind"]=="test" && last["kind"]=="end" && first["node"]==last["node"]
             && first["node"]==format!("tests/test_more.py::{suffix}"),"pytest entry")?;
        let mut i=1;
        let expected=if mutated {vec![(p["method"].clone(),"call"),(p["method"].clone(),"return")]}
            else {vec![(json!("relative_seek"),"call"),(json!("seek"),"call"),(json!("seek"),"return"),(json!("relative_seek"),"return")]};
        while i<rows.len()-1 {
            let frame=&rows[i];
            need(frame["kind"]=="call" && frame["source"]==wanted && frame["test"]==test
                && frame["definition"]==p["definitions"][0]["line"],"python provider")?;
            calls.push(frame["caller"].clone());
            i+=1;
            for (method,event) in &expected {
                let r=rows.get(i).ok_or("missing state")?;
                need(r["kind"]=="state" && r["event"]==json!([method,event]),"missing or out-of-order state")?;
                states.push(r["state"].clone());
                i+=1;
            }
        }
        need(i==rows.len()-1,"state count")?;
    } else {
        let mut loads=std::collections::BTreeMap::new();
        let mut offsets=Vec::new();
        for row in rows {
            if row["kind"]=="loaded" {
                let id=row["script"].as_str().ok_or("script")?;
                need(loads.insert(id,json!([row["file"],row["sha"]])).is_none(),"repeated script")?;
                continue;
            }
            need(row["kind"]=="state" && row["method"]==p["method"]
              && loads.get(row["script"].as_str().ok_or("callee")?)==Some(&wanted)
              && loads.get(row["test"].as_str().ok_or("entry")?)==Some(&test),"JS provider")?;
            if calls.last()!=Some(&row["caller"]) {
                calls.push(row["caller"].clone());
                offsets.push(Vec::new());
            }
            offsets.last_mut().unwrap().push(row["line"].as_u64().ok_or("position")?-24);
            states.push(row["state"].clone());
        }
        for order in offsets {
            need(if mutated {order==[1,4]} else {order==[1,7,8,11] || order==[1,4,5,11]},"missing or out-of-order state")?;
        }
    }
    let expected=&p["expected"]["callers"];
    need(!calls.is_empty() && if mutated {calls==[expected[0].clone()]} else {json!(calls)==*expected},"caller identity")?;
    Ok(json!({"calls":calls,"states":states,"loaded":wanted,"test":test,"status":m["status"],
        "matches_reference":!mutated && m["status"]==0 && p["expected"]["states"]==json!(states)}))
}

fn check(c:&RunConfig,p:&V,b:&BatchOutput,review:&V,out:&mut Vec<V>)->Result<(),String> {
    tools(&parse(include_str!("/trial/oracle.json"))?)?;
    let ticket=p["ticket"].as_str().ok_or("ticket")?;
    let root=Path::new("/trial/raw").join(ticket);
    let mut entries=Vec::new();
    for file in fs::read_dir(&root).map_err(|e|e.to_string())?.flatten() {
        let path=file.path();
        if path.extension().is_none_or(|x|x!="events") {continue;}
        let m=parse(&read(path.with_extension("json"))?)?;
        need(m["attempt"].as_str()==path.file_stem().and_then(|s|s.to_str()) && m["ticket"]==ticket,"ticket")?;
        entries.push((m,path));
    }
    entries.sort_by(|x,y|x.0["start"].as_f64().unwrap().total_cmp(&y.0["start"].as_f64().unwrap()));
    let failed=b.void.is_some();
    need(entries.len()==if failed {2} else {3},"unexpected invocation count")?;
    let target=&c.files[0];
    let actual=sha(c.source_root.join(target))?;
    let mut end=0.;
    let mut adverse=Vec::new();
    for (i,(m,file)) in entries.iter().enumerate() {
        need(m["start"].as_f64().unwrap()>=end,"overlap")?;
        end=m["end"].as_f64().ok_or("end")?;
        let mutant=!failed && i==1;
        let hash=if mutant {review["planned"][0]["sha256"].as_str().ok_or("plan")?}else{&actual};
        need(m["files"][target]==hash && m["files"][p["test"].as_str().unwrap()]==p["test_sha"],"artifact")?;
        need(m["status"]==u8::from(failed||mutant),"project exit")?;
        let text=read(file)?;
        let rows=text.lines().map(parse).collect::<Result<Vec<_>,_>>()?;
        let mut r=frames(p,&rows,m,target,hash,mutant)?;
        if i==0 {
            let other=p["definitions"].as_array().unwrap().iter().find(|f|f["path"]!=*target).ok_or("namesake")?;
            let rejects=|items:&[V],path:&str,h:&str|frames(p,items,m,path,h,false).is_err();
            let mut mixed=rows.clone();
            mixed[0]["attempt"]=json!("foreign");
            let mut reverse=rows.clone();
            let idx:Vec<_>=rows.iter().enumerate().filter(|(_,r)|r["kind"]=="state").map(|(i,_)|i).collect();
            reverse.swap(idx[0],idx[1]);
            need(rejects(&rows,other["path"].as_str().unwrap(),hash) && rejects(&rows,target,"stale")
                 && rejects(&mixed,target,hash) && rejects(&reverse,target,hash),"adverse evidence accepted")?;
            adverse.extend(["namesake","stale","mixed","reordered"]);
        }
        r["attempt"]=m["attempt"].clone();
        r["mutated"]=json!(mutant);
        r["events_sha256"]=json!(digest(text.as_bytes()));
        r["log_sha256"]=json!(sha(file.with_extension("log"))?);
        r["controls"]=json!(adverse);
        out.push(r);
    }
    need(!p["choice"].is_null(),"unknown dispatch despite observed provider")?;
    need(out.iter().filter(|r|r["mutated"]==false).all(|r|r["matches_reference"]==true),"observed difference")
}

pub fn collect(c:&RunConfig,p:&V,b:&BatchOutput,review:&V)->V {
    let mut workers=Vec::new();
    let gap=check(c,p,b,review,&mut workers).err();
    json!({"selection":p,"invocations":workers,"gap":gap,"publication":false})
}
