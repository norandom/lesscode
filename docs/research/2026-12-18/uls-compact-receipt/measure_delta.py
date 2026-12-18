from pathlib import Path
import difflib,os
s=Path(os.environ['A']);w=s.parents[3]
p=s/'invocation.rs';new=p.read_text();t=new
start=t.index('fn shared(');end=t.index('pub fn validate(',start);t=t[:start]+t[end:]
t=t.replace('obs:&Value,expected:&str,o:&Contract,files:&Value,language:&str)->Result<(),String>{','obs:&Value,expected:&str,o:&Contract,files:&Value)->Result<(),String>{')
t=t.replace('require(matches!(obs["receipt"].as_str(),Some("invocation-v3"|"invocation-v4"))\n        && obs["plan"]==rule["plan"]','require(obs["receipt"]=="invocation-v3" && obs["plan"]==rule["plan"]')
start=t.index('    if obs["receipt"]=="invocation-v4" {');end=t.index('    require(!unresolved',start);t=t[:start]+t[end:]
t=t.replace('''    obs["receipt"]=json!("invocation-v4");
    obs["shared"]=shared(rule,&json!(v.run),&obs,&files,&c.declaration.language);
    let result=validate(rule,&json!(v.run),&obs,&expected,contract,&files,&c.declaration.language);''','''    let result=validate(rule,&json!(v.run),&obs,&expected,contract,&files);''')
assert t!=new
(w/'invocation-compact.diff').write_text(''.join(difflib.unified_diff(t.splitlines(True),new.splitlines(True),fromfile='R341/invocation.rs',tofile='R365/invocation.rs')))
p=s/'observation.rs';new=p.read_text();t=new.replace('super::invocation::validate(rule,&v["run"],&item["observation"],&expected,self,&files,&d.language)','super::invocation::validate(rule,&v["run"],&item["observation"],&expected,self,&files)')
(w/'observation-compact.diff').write_text(''.join(difflib.unified_diff(t.splitlines(True),new.splitlines(True),fromfile='R341/observation.rs',tofile='R365/observation.rs')))
for name in ('invocation-compact.diff','observation-compact.diff'):
 lines=(w/name).read_text().splitlines();print(name,'added',sum(x.startswith('+') and not x.startswith('+++') for x in lines),'removed',sum(x.startswith('-') and not x.startswith('---') for x in lines))
