"""Run in the disposable 88d7c099 export after setup. Never edit the original driver."""
import os,shutil,json
from pathlib import Path
src=Path('native/src')
prior=Path('previous/native/src')
kit=Path(os.environ['A'])
def cut(s,a,b):
    return s[s.index(a):s.index(b,s.index(a)+len(a))]
def swap(s,old,new):
    assert s.count(old)==1,old
    return s.replace(old,new)
files={}
def add(name,s):
    files[name]=s
def write(name,s):
    path=src/name
    path.parent.mkdir(exist_ok=True)
    path.write_text(s)
for file in ['attempt','check','evidence','record','plan','declaration']:
    name='step/'+file+'.rs'
    text=(prior/name).read_text()
    if file=='declaration':
        text=swap(text,'matches!(d.language.as_str(),"python"|"javascript")','crate::adapters::observe::supported(&d.language)')
    write(name,text)
mod=src/'adapters/mod.rs'
if 'mod observe;' not in mod.read_text():mod.write_text(mod.read_text()+'pub(crate) mod observe;\n')
shutil.copy('oracle.json','native/tests/fixtures/oracle.json')
a=(kit/'observe.rs').read_text()
old=(prior/'adapters/driver/selected.rs').read_text()
a+=cut(old,'fn tools','pub fn before')
add('adapters/observe.rs',a)
# Retain the reviewed per-language checks from R416.
b=cut(old,'pub fn before','fn frames')
body=cut(b,'    let evidence=if py','    let mut defs')
b=swap(b,body,'    let evidence=receiver(root,&code,py,dual)?;\n')
b+='fn receiver(root:&Path,code:&str,py:bool,dual:bool)->R<V>{\n'+body+'    Ok(evidence)\n}\n'
body=cut(b,'    let mut defs','    let choice')
b=swap(b,body,'    let defs=definitions(root,source,other,entry)?;\n')
b+='fn definitions(root:&Path,source:&str,other:&str,entry:&str)->R<Vec<V>>{\n'+body+'    Ok(defs)\n}\n'
b=swap(b,'parse(include_str!("../../../tests/fixtures/oracle.json"))?','oracle()')
body=cut(b,'    let ticket=c.test.last()', '    let oracle=oracle()')
b=swap(b,body,'    let ticket=command(c,a,lang)?;\n')
b+="fn command<'a>(c:&'a RunConfig,a:&RunArgs,lang:&str)->R<&'a str>{\n"+body+"    Ok(ticket)\n}\n"
body=cut(b,'    for n in expect','    Ok(json!')
b=swap(b,body,'    callers(expect,&code,method)?;\n')
b+='fn callers(expect:&V,code:&str,method:&str)->R<()>{\n'+body+'    Ok(())\n}\n'
add('adapters/observe/binding.rs','use super::*;\n'+b)
e=cut(old,'fn frames','fn check(')
py=cut(e,'        let suffix=','    } else {\n        let mut loads')
js=cut(e,'        let mut loads=','    }\n    let expected=&p')
for body,name in [(py,'python'),(js,'javascript')]:
    e=swap(e,body,'        (calls,states)='+name+'(p,rows,&wanted,&test,mutated)?;\n')
    body=body.replace('==wanted','==*wanted').replace('==test','==*test').replace('Some(&wanted)','Some(wanted)').replace('Some(&test)','Some(test)')
    e+='fn '+name+'(p:&V,rows:&[V],wanted:&V,test:&V,mutated:bool)->R<(Vec<V>,Vec<V>)>{\n    let mut calls=Vec::new();let mut states=Vec::new();\n'
    if name=='python':e+='    let first=&rows[0];\n'
    e+=body+'    Ok((calls,states))\n}\n'
e=e.replace('fn frames','pub(super) fn frames').replace('    let mut calls=Vec::new();\n    let mut states=Vec::new();','    let (calls,states);')
add('adapters/observe/events.rs','use super::*;\n'+e)
t=cut(old,'fn check(c:','pub fn collect')
t=t.replace('b:&BatchOutput','failed:bool').replace('    let failed=b.void.is_some();','')
t=t.replace('tools(&parse(include_str!("../../../tests/fixtures/oracle.json"))?)?','tools(&oracle())?')
collect=cut(t,'    let ticket=','    need(entries.len()')
t=swap(t,collect,'    let entries=logs(p)?;\n')
t+='fn logs(p:&V)->R<Vec<(V,std::path::PathBuf)>>{\n'+collect+'    Ok(entries)\n}\n'
tests=cut(t,'            let other=','            adverse.extend')
t=swap(t,tests,'            adverse_controls(p,&rows,m,target,hash)?;\n')
t+='fn adverse_controls(p:&V,rows:&[V],m:&V,target:&str,hash:&str)->R<()>{\n'+tests.replace('rows.clone()','rows.to_vec()').replace('!=*target','!=target')+'    Ok(())\n}\n'
t+="""
pub(super) fn collect(c:&RunConfig,selection:V,receipt:&V)->R<Observation>{
    let mut workers=Vec::new();
    let gap=check(c,&selection,receipt["void"].is_string(),&receipt["review"],&mut workers).err();
    let invocations=serde_json::from_value(V::Array(workers)).map_err(|e|e.to_string())?;
    Ok(Observation{selection,invocations,gap,publication:false})
}
"""
t=t.replace('rejects(&rows,','rejects(rows,').replace('let mut r=frames','let r=frames')
body=cut(t,'        r["attempt"]=m','        out.push(r);')
t=swap(t,body+'        out.push(r);','        out.push(stamp(r,m,mutant,&text,file,&adverse)?);')
t+='fn stamp(mut r:V,m:&V,mutant:bool,text:&str,file:&Path,adverse:&[&str])->R<V>{\n'+body+'    Ok(r)\n}\n'
add('adapters/observe/capture.rs','use super::*;\nuse super::events::frames;\n'+t)
p=(prior/'step/publication.rs').read_text().replace('process::Command,','')
p=swap(p,cut(p,'fn oracle()', 'pub(in crate::step) fn active'),'''use crate::adapters::observe::{self, Arm,Project,oracle};
#[path="checked_arm.rs"] mod runner;
#[path="observation_receipt.rs"] mod receipt;
use receipt::{shared,verdict_for};
use runner::arm;
''')
p=swap(p,cut(p,'    let py=d.language','    let policy_file'),'''    let project=Project::select(&d.language)?;
    let Project{key:lang,file,test,method,input,..}=project;
''')
p=swap(p,cut(p,'    let (lang,file','    need((py ||'), '')
p=p.replace('(py || d.language=="javascript") && ','').replace('d.test==["python","/trial/probe.py",lang]','project.command(&d.test)')
p=p.replace('{"lang":lang,"language"', '{"input":input,"lang":lang,"language"')
p=p.replace('let policy_file=|name:&str|revisions::blob(&c.repo,&c.base_tree[name]);','let policy_file=|name:&str|revisions::blob(&c.repo,c.base_tree.get(name).ok_or("missing policy file")?);')
p=p.replace('sha(&policy_file(observer)?)==review.tools[observer]','Some(&sha(&policy_file(observer)?))==review.tools.get(observer)')
p=p.replace('d.focus[file]==[method]', 'd.focus.get(file).is_some_and(|x|x==&[method])')
arm=cut(p,'fn arm(c:', '// Preserve')
p=swap(p,arm,'')
arm=arm[:arm.index('    let exe=')]+cut(arm,'    let mut test','    save(out.join')+'    observe::execute(&out,config)\n}\n'
arm=arm.replace('fn arm(c:&Context,p:&V,','pub(super) fn arm(c:&Context,').replace('->R<V>','->R<Arm>').replace('"source_root":src,','').replace('"expect_snapshot":parse(&inv.stdout)?["snapshot"],','')
add('step/checked_arm.rs','use super::*;\n'+arm)
shared=cut(p,'fn shared','pub(in crate::step) fn check')
p=swap(p,shared,'')
refs=cut(shared,'        let mut refs=','        sides[side]=')
shared=swap(shared,refs,'        let path=format!("/{side}/worker/invocations");\n        let refs=references(side,p,obs,&path,&mut open)?;\n').replace('        let calls=w["invocations"].as_array().ok_or("calls")?;','')
shared=shared.replace('fn shared','pub(super) fn shared').replace('fn verdict_for','pub(super) fn verdict_for')
shared+='fn references(side:&str,p:&V,obs:&V,path:&str,open:&mut Vec<V>)->R<Vec<V>>{\nlet w=&obs[side]["worker"];let s=&w["selection"];let calls=w["invocations"].as_array().ok_or("calls")?;\n'+refs.replace('let path=format!("/{side}/worker/invocations");','')+'Ok(refs)\n}\n'
add('step/observation_receipt.rs','use super::*;\n'+shared)
p=swap(p,cut(p,'    let mut obs=json!','    let partial='),'''    let upstream=upstream(c,id,&history)?;
    let original=arm(c,id,"base")?;
    need(original.killed,"invalid baseline")?;
    let candidate=arm(c,id,"step")?;
    let failed=candidate.different();
    let mut obs=json!({"base":original,"step":candidate});
    if let Some(value)=upstream {obs["upstream"]=json!(value);}
    let compact=shared(&p,id,&obs)?;
''')
p=swap(p,cut(p,'    let mut handoff=None;','    let doc='),'''    let mut handoff=if failed {Some(witness(a.prior(),&p,id,&history,&original,&candidate)?)}else{None};
''')
p+="""
fn upstream(c:&Context,id:&str,history:&V)->R<Option<Arm>>{
    if !history.is_null(){return Ok(None);}
    let value=arm(c,id,"upstream")?;
    need(value.killed,"upstream did not pass")?;
    Ok(Some(value))
}
fn witness(prior:Option<&str>,p:&V,id:&str,history:&V,original:&Arm,candidate:&Arm)->R<V>{
    let before=original.states()?;
    let after=candidate.states()?;
    need(candidate.exit==3 && before!=after,"no difference")?;
    let index=before.iter().zip(after).position(|(x,y)|x!=y).ok_or("position")?;
    Ok(json!({"id":id,"root":history["first"]["id"].as_str().unwrap_or(id),"prior":prior,
         "before":before,"after":after,"first_difference":index,"base":p["baseline"],"candidate":p["candidate"],
         "tests":p["tests"],"source":p["source"],"input":p["input"]}))
}
"""
p=p.replace('H-ULS-351 only','H-ULS-354 only')
# Reconstruct the last compiled candidate for independent controls.
# Cycle four never compiled. Preserve it for diagnosis only.
if os.getenv('CYCLE')=='3':
    p=swap(p,cut(p,'fn upstream(c:','fn witness('),'')
    p=swap(p,'    let upstream=upstream(c,id,&history)?;', '''    let upstream=if history.is_null(){
        let value=arm(c,id,"upstream")?;
        need(value.killed,"upstream did not pass")?;
        Some(value)
    }else{None};''')
reader=cut(p,'pub(super) fn partial','fn witness(')
p=swap(p,reader,'#[path="selected_reader.rs"] mod reader;\npub(super) use reader::{partial,validate};\n')
add('step/selected_reader.rs','use super::*;\n'+reader.replace('pub(super) fn','pub(in crate::step::attempt) fn'))
body=cut(p,'    let policy_file=','    for p in trees::changed_paths')
p=swap(p,body,'    reviewed(c,&review,&project)?;\n')
p+='fn reviewed(c:&Context,review:&Review,project:&Project)->R<()> {\n    let d=&c.declaration; let Project{file,test,method,observer,..}=*project;\n'+body+'    Ok(())\n}\n'
add('step/publication.rs',p)
# Rustfmt operates on the whole candidate before any gate result.
config=Path('native/complexity-budgets.json')
v=json.loads(config.read_bytes())
v['files']=[b for b in v['files'] if b['path'] not in files]
for name,s in files.items():
    write(name,s)
    v['files'].append(dict(path=name,max_logical_units=300,owner='unified-language-support',
       allocation='Typed project observations through the existing isolated runner',disposition=None))
config.write_text(json.dumps(v,indent=1)+'\n')
