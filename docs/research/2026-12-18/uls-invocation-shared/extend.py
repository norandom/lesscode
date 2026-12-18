from pathlib import Path
import os
s=Path(os.environ['A'])
p=s/'invocation.rs'
t=p.read_text()
old='pub fn validate(rule:&Value,run:&Value,obs:&Value,expected:&str,o:&Contract,files:&Value)->Result<(),String>{'
assert t.count(old)==1
t=t.replace(old,'''fn shared(rule:&Value, run:&Value, obs:&Value, files:&Value, language:&str)->Value {
    let mut open=Vec::new();
    let mut sides=serde_json::Map::new();
    for side in ["base","step"] {
        let x=&obs[side];
        if x["complete"]!=true {open.push(json!({"side":side,"kind":"mutation-incomplete"}));}
        let calls=&x["calls"];
        if !calls.as_array().is_some_and(|a|a.len()==2 && a.iter().all(|v|
            v["events"].is_array() && v["loaded"].as_object().is_some_and(|m|!m.is_empty()))) {
            open.push(json!({"side":side,"kind":"effect-or-load-missing"}));
        }
        sides.insert(side.into(),json!({"source":if side=="base"{&rule["files"]}else{files},
            "test":x["tests"],"loaded":[calls[0]["loaded"].clone(),calls[1]["loaded"].clone()],
            "effects":[calls[0]["events"].clone(),calls[1]["events"].clone()],
            "calls":calls}));
    }
    json!({"schema":"uls-shared-v2","language":language,"run":run,"sides":sides,
        "status":if open.is_empty(){"complete"}else{"partial"},"open":open})
}

pub fn validate(rule:&Value,run:&Value,obs:&Value,expected:&str,o:&Contract,files:&Value,language:&str)->Result<(),String>{''')
old='    require(obs["receipt"]=="invocation-v3" && obs["plan"]==rule["plan"]'
assert t.count(old)==1
t=t.replace(old,'''    require(matches!(obs["receipt"].as_str(),Some("invocation-v3"|"invocation-v4"))
        && obs["plan"]==rule["plan"]''')
old='    require(!unresolved,"required mutation unresolved")'
assert t.count(old)==1
t=t.replace(old,'''    if obs["receipt"]=="invocation-v4" {
        let made=shared(rule,run,obs,files,language);
        require(obs["shared"]==made && made["status"]=="complete" && made["open"]==json!([]),
            "partial or inconsistent shared receipt")?;
    }
    require(!unresolved,"required mutation unresolved")''')
old='    let result=validate(rule,&json!(v.run),&obs,&expected,contract,&files);'
assert t.count(old)==1
# Make v4 and shared after native worker rows, before validation.
t=t.replace(old,'''    obs["receipt"]=json!("invocation-v4");
    obs["shared"]=shared(rule,&json!(v.run),&obs,&files,&c.declaration.language);
    let result=validate(rule,&json!(v.run),&obs,&expected,contract,&files,&c.declaration.language);''')
p.write_text(t)
p=s/'observation.rs'
t=p.read_text()
old='super::invocation::validate(rule,&v["run"],&item["observation"],&expected,self,&files)'
assert t.count(old)==1
t=t.replace(old,'super::invocation::validate(rule,&v["run"],&item["observation"],&expected,self,&files,&d.language)')
p.write_text(t)
