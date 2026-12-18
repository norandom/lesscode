"""Research-only private partial receipt branch for the R365 scratch core."""
import os
from pathlib import Path

step = Path(os.environ['A'])
verdict = step / 'verdict.rs'
source = verdict.read_text()
needle = '    pub fault: Option<serde_json::Value>,\n'
assert source.count(needle) == 1
source = source.replace(needle, needle + '''    #[serde(skip_serializing_if="Option::is_none")]
    pub partial: Option<serde_json::Value>,
''')
needle = 'observation_sha256: None, repair:None, fault:None,'
assert source.count(needle) == 1
source = source.replace(needle, needle + ' partial:None,')
verdict.write_text(source)

check = step / 'check.rs'
source = check.read_text()
needle = '            judge_by_runs(context, pack, args, &mut verdict, watch)?;\n        }\n        verdict.write(context)?;'
assert source.count(needle) == 1
source = source.replace(needle, '''            judge_by_runs(context, pack, args, &mut verdict, watch)?;
            if verdict.result != ACCEPTED && selected.is_some() {
                let partial = partial_receipt(context,args,&verdict);
                verdict.partial = partial;
            }
        }
        verdict.write(context)?;''')
source += '''
// A refused reviewed check keeps its run-bound partial witness private.
fn partial_receipt(c:&Context,args:&CheckArgs,v:&Verdict)->Option<serde_json::Value>{
    use crate::specimen_runner::sha256_hex_bytes;
    use serde_json::{json,Map,Value};
    let run_id=v.run.as_deref()?;
    let mut sides=Map::new();
    let mut open=Vec::new();
    for side in ["base","step"] {
        let name=format!("{side}-run.json");
        let raw=std::fs::read(args.work.join(&name)).ok()?;
        if v.generated.get(&name)? != &sha256_hex_bytes(&raw) {return None}
        let run:Value=serde_json::from_slice(&raw).ok()?;
        let source=&run["source_files_sha256"];
        let test=&run["test_files_sha256"];
        if run["receipt"]!="deconvolution-run-v1" || run["language"]!=c.declaration.language
            || !source.as_object().is_some_and(|x|!x.is_empty() && x.values().all(|v|v.as_str().is_some_and(|s|s.len()==64)))
            || !test.as_str().is_some_and(|s|s.len()==64) {return None}
        sides.insert(side.into(),json!({"source":source,"test":test,"calls":null,"references":[]}));
        for kind in ["calls-unavailable","loaded-artifacts-missing","ordered-effects-missing","mutation-incomplete"] {
            open.push(json!({"side":side,"kind":kind}));
        }
    }
    open.push(json!({"side":"step","kind":"failed-public-test"}));
    open.push(json!({"side":"step","kind":"protected-repair-missing"}));
    Some(json!({"schema":"uls-shared-v2","language":c.declaration.language,
        "run":run_id,"sides":sides,"status":"partial","open":open}))
}
'''
check.write_text(source)
