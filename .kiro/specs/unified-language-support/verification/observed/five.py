"""Run in the offline compiler image with /trial/rt and the core binary."""
from pathlib import Path
import os,json,hashlib,subprocess,sys
def sha(data):
    return hashlib.sha256(data).hexdigest()
def compact(v):
    return json.dumps(v,sort_keys=True,separators=(',',':'))
def digest(path):
    return sha(Path(path).read_bytes())
core=sys.argv[1]
language=sys.argv[2]
root=Path.cwd()/language
repo=root/'repo'
repo.mkdir(parents=True)
os.chdir(repo)
def git(*args):
    return subprocess.check_output(['git','-c','user.name=case','-c','user.email=case@example.invalid',*args],text=True).strip()
def commit(title,*files):
    git('add',*files)
    git('commit','-qm',title)
    return git('rev-parse','HEAD')
git('init','-qb','main')
decl='.kiro/specs/meter/step.json'
verdict='.kiro/specs/meter/verdict.json'
evidence='.kiro/specs/meter/evidence.json'
ledger='.kiro/steps/ledger.jsonl'
Path(decl).parent.mkdir(parents=True)
worker='worker.py'
Path(worker).write_bytes((Path(__file__).parent/worker).read_bytes())
tools=['/usr/bin/python3',worker]
extra={}
if language=='python':
    source,test='meter.py','test_meter.py'
    body='def meter(n):\n    if n > 3:\n        return 5\n    return n\n'
    suite="""import meter,os,json
def test_verify():
    with open(os.environ["RESULT"],"w") as out:
        json.dump([meter.meter(2),meter.meter(1)],out)
""".replace('meter(1)','meter(4)')
    tools+=['/trial/rt/pip/pytest/__init__.py','/trial/rt/pip/xdist/plugin.py']
    marker='# protected-input\n'
elif language in ('javascript','typescript'):
    js=language=='javascript'
    if js:extra['package.json']='{"type":"commonjs"}'
    ext='js' if js else 'ts'
    source,test='meter.'+ext,'check.'+ext
    body='function meter(n) {\n if (n > 3) { return 5; }\n return n;\n}\nmodule.exports = meter;\n'
    suite="""const call = require('./meter');
require('fs').writeFileSync(process.env.RESULT, JSON.stringify([call(2),call(4)]));
"""
    tools+=['/trial/rt/node']
    if not js:
        body='export '+body.replace('module.exports = meter;\n','').replace('meter(n)','meter(n: number)')
        suite="""declare const require: any, process: any;
import {meter as call} from './meter';
"""+suite.split('\n',1)[1]
        tools+=['/trial/rt/ts/lib/tsc.js']
    marker='// protected-input\n'
elif language=='java':
    Path('tests').mkdir()
    source,test='Meter.java','tests/Check.java'
    body='class Meter {\n static int meter(int n) {\n if (n > 3) { return 5; }\n return n;\n }\n}\n'
    suite="""import java.nio.file.*;
class Check {
 public static void main(String[] args) throws Exception {
    Files.writeString(Path.of(System.getenv("RESULT")), "["+Meter.meter(2)+","+Meter.meter(4)+"]");
 }
}
"""
    tools+=['/trial/rt/jdk/bin/java','/trial/rt/jdk/bin/javac','/trial/rt/jdk/lib/modules']
    marker='// protected-input\n'
else:
    source,test='src/lib.rs','tests/check.rs'
    Path('src').mkdir()
    Path('tests').mkdir()
    extra['Cargo.toml']='[package]\nname="meter"\nversion="0.1.0"\nedition="2021"\n'
    body='pub fn meter(n:i32)->i32 {\n if n > 3 { return 5; }\n return n;\n}\n'
    suite="""#[test]
fn verify(){
    std::fs::write(std::env::var("RESULT").unwrap(),format!("[{},{}]",meter::meter(2),meter::meter(4))).unwrap();
}
"""
    tools+=['/usr/local/cargo/bin/cargo','/cargo/bin/cargo-nextest',subprocess.check_output(['rustup','which','rustc'],text=True).strip()]
    marker='// protected-input\n'
for p,v in extra.items():Path(p).write_text(v)
Path(source).write_text(body)
Path(test).write_text(suite)
d=dict(step='meter',spec='meter',branch='main',observer='ordered-state-v1',scope=[source],test_paths=[test],language=language,
    test=tools[:2]+[language,source,test],run=dict(timeout_floor_s=15,timeout_ceiling_s=60,workers=1),
    focus={source:['meter']},outputs=dict(verdict=verdict,evidence=evidence,ledger=ledger))
contract=dict(source=source,test=test,input=2,initial=0,states=[2],entry='verify',provider='meter',mutation=1,
    assumptions=['integer input, isolated process'],declaration_sha256=sha(compact(d).encode()),regression_sha256=sha((suite+marker).encode()))
Path('oracle.json').write_text(compact(contract))
row=dict(schema=2,branch='main',step='meter',observer=d['observer'],sources=[source],tests=[test],build_inputs=[worker,*extra],
    observer_source=worker,projection='oracle.json',tools={p:digest(p) for p in tools},
    pairs=[dict(component='meter',location=source,language=language,crossing=False,observations=['ordered-state'])])
Path('.kiro/observers.json').write_text(compact([row]))
base=commit('review','.')
os.environ['LESSCODE_REVIEW_REVISION']=base
d.update(base=base)
Path(decl).write_text(compact(d))
commit('declare',decl)
def run(stage,cmd,code,*extra):
    args=[core,'step',cmd]
    if cmd=='guard':args+=['--branch','main','--revision','HEAD']
    else:args+=['--declaration',decl]
    if cmd in ('check','plan'):args+=['--work',str(root/stage)]
    if cmd=='plan':args+=['--out',str(root/(stage+'.json'))]
    p=subprocess.run([*args,*extra],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    (root/(stage+'-'+cmd+'.log')).write_text(p.stdout)
    print(language,stage,cmd,p.returncode,flush=True)
    assert p.returncode==code,p.stdout[-1200:]
    if cmd=='check':
        v=json.loads(Path(evidence).read_text())
        (root/(stage+'-check.json')).write_text(compact(v))
        return v
    return p.stdout
Path(source).write_text(body.replace('return n','return 7'))
commit('fault',source)
run('fault','plan',0)
fault=run('fault','check',1)
assert fault['first']==0 and not fault['open'],fault['open']

Path(source).write_text(body.replace('return n','return 8'))
commit('intervening fault',source)
run('second','plan',0)
second=run('second','check',1)
assert second['plan']['witnesses'][0]['run']==fault['run'] and second['first']==0
Path(test).write_text(suite+marker)
commit('protect',test)
Path(source).write_text(body)
commit('repair',source)
assert 'wrong refusal predecessor' in run('wrong','plan',3,'--protect-refusal',fault['run'])
assert 'stale' in run('second','check',2)['open'][0]
run('repair','plan',0,'--protect-refusal',second['run'])
repair=run('repair','check',int(os.getenv('EXPECTED','2')))
assert repair['open']==[],repair['open']
assert set(repair['controls'])=={fault['run'],second['run']}
for case in repair['plan']['witnesses']:
    r=repair['controls'][case['run']]
    assert r['calls'][0]['exit']==1 and r['calls'][0]['states']==case['observed']
print(language,'repair verified',flush=True)
if os.getenv('EXPECTED')=='0':
    run('once','record',0)
    before=Path(ledger).read_bytes()
    run('twice','record',0)
    assert before==Path(ledger).read_bytes()
    commit('evidence',ledger,verdict,evidence)
    run('committed','guard',0)
    print(language,'guard verified',flush=True)
