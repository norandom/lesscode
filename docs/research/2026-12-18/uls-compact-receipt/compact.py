from pathlib import Path
import os
p=Path(os.environ['A'])/'invocation.rs'
t=p.read_text();start=t.index('fn shared(');end=t.index('pub fn validate(',start)
new='''fn shared(rule:&Value, run:&Value, obs:&Value, files:&Value, language:&str)->Value {
    let mut open=Vec::new();
    let mut sides=serde_json::Map::new();
    for side in ["base","step"] {
        let x=&obs[side];
        if x["complete"]!=true {open.push(json!({"side":side,"kind":"mutation-incomplete"}));}
        let calls=&x["calls"];
        let mut references=Vec::new();
        for index in 0..2 {
            let effects=&calls[index]["events"];
            let loaded=&calls[index]["loaded"];
            if !effects.is_array() || !loaded.as_object().is_some_and(|m|!m.is_empty()) {
                open.push(json!({"side":side,"call":index,"kind":"effect-or-load-missing"}));
            }
            references.push(json!({
                "effects":format!("/{side}/calls/{index}/events"),
                "effects_sha256":sha(effects.to_string().as_bytes()),
                "loaded":format!("/{side}/calls/{index}/loaded"),
                "loaded_sha256":sha(loaded.to_string().as_bytes())
            }));
        }
        sides.insert(side.into(),json!({"source":if side=="base"{&rule["files"]}else{files},
            "test":x["tests"],"calls":format!("/{side}/calls"),"references":references}));
    }
    json!({"schema":"uls-shared-v2","language":language,"run":run,"sides":sides,
        "status":if open.is_empty(){"complete"}else{"partial"},"open":open})
}

'''
p.write_text(t[:start]+new+t[end:])
