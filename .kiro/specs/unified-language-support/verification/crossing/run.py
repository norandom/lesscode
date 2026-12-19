"""Run from a fresh output directory with R427 extracted beside the pinned Node."""
import hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
assert __debug__
core, root, key = sys.argv[1:]
here = Path(__file__).resolve().parent
root = Path(root)
old = root/'replay/crossing'
node = str(root/'node')
out = Path.cwd()/key
repo = out/'repo'
shutil.copytree(old/'arms/base', repo)
os.chdir(repo)

def git(*args):
    return subprocess.check_output(['git','-c','user.name=operator','-c','user.email=operator@example.invalid',*args],text=True).strip()

def commit(msg):
    git('add','-f','.')
    git('commit','-qm',msg)
    return git('rev-parse','HEAD')

def compact(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'))

def sha(blob):
    return hashlib.sha256(blob).hexdigest()

def digest(name):
    return sha(Path(name).read_bytes())

def run(cmd,rc):
    args = [core,'step',cmd]
    if cmd=='guard': args += ['--branch','main','--revision','HEAD']
    else: args += ['--declaration',decl]
    if cmd in ('check','plan'): args += ['--work',str(out/'work')]
    if cmd=='plan': args += ['--out',str(out/'plan.json')]
    proc = subprocess.run(args,capture_output=True,text=True,timeout=240)
    (out/(cmd+'.log')).write_text(proc.stdout+proc.stderr)
    print(key,cmd,proc.returncode,flush=True)
    assert proc.returncode==rc,(proc.stdout+proc.stderr)[-1000:]

# The reviewed endpoint bytes are from the prior experiment, independent
# of the locally assembled candidate, including the negative controls.
policy = json.loads((root/'frozen/policy').read_bytes())
arms = policy['arms']
assert digest(node)==policy['tools']['/trial/tools/node']
def verify(which):
    assert {str(f):digest(f) for f in Path('.').rglob('*') if f.is_file() and '.git' not in f.parts and '.kiro' not in f.parts and f.name not in ('worker.mjs','probe.mjs','oracle.json')} == arms[which]
verify('base')
git('init','-qb','main')
decl='.kiro/specs/import/step.json'
verdict='.kiro/specs/import/verdict.json'
evidence='.kiro/specs/import/evidence.json'
ledger='.kiro/steps/ledger.jsonl'
Path(decl).parent.mkdir(parents=True)
src='dist/esm/validate.js'
test='dist/esm/test/v35.test.js'
worker='worker.mjs'
probe='probe.mjs'
for f in [worker,probe]: shutil.copyfile(here/f,f)
paths=['src/bin/uuid','dist/esm/bin/uuid','src/uuid-bin.ts','dist/esm/uuid-bin.js']
d=dict(step='import',spec='import',branch='main',observer='ordered-state-v1',scope=[src],test_paths=[test],language='javascript',
    test=[node,worker,src,test],run=dict(timeout_floor_s=15,timeout_ceiling_s=60,workers=1),
    focus={src:['validate']},outputs=dict(verdict=verdict,evidence=evidence,ledger=ledger))
expected='both' if key.startswith('stale') or key=='missing' else key
crossing=dict(node=node,probe=probe,request='../uuid-bin.js',artifacts=[[arms[k][p] for p in paths] for k in ['base',expected]],
    inputs=[['v5',name,ns] for name,ns in [('example.com','DNS'), ('café','URL'), (' example.com ','DNS'), ('example.com',' DNS ')]])
contract=dict(source=src,test=test,input=['6ba7b810-9dad-11d1-80b4-00c04fd430c8','wrong',None],initial=None,states=[True,False,False],
    entry='node:test',provider='validate',mutation=1,assumptions=['uuid ESM, CLI v5, reviewed prebuilt outputs'],
    declaration_sha256=sha(compact(d).encode()),crossing=crossing)
Path('oracle.json').write_text(compact(contract))
pairs=[dict(component='library',location=src,language='javascript',crossing=False,observations=['ordered-state'])]
for i,(p,role) in enumerate(zip(paths,['source','launcher','source','emit'])):
    pairs.append(dict(component='launcher' if i<2 else 'handler',location=p,language='typescript' if i==2 else 'javascript',crossing=True,observations=[role]))
review=dict(schema=2,branch='main',step='import',observer=d['observer'],sources=[src,*paths],tests=[test],build_inputs=[worker,probe,'package.json'],
    observer_source=worker,projection='oracle.json',tools={p:digest(p) for p in [node,worker,probe]},pairs=pairs)
Path('.kiro/observers.json').write_text(compact([review]))
base=commit('Review operators and both endpoint transformations')
os.environ['LESSCODE_REVIEW_REVISION']=base
for i,p in enumerate(paths):
    if expected in ('both','caller' if i<2 else 'callee'):
        shutil.copyfile(old/'arms'/('caller' if i<2 else 'callee')/p,p)
verify(expected)
if key=='missing': Path(paths[3]).unlink()
if key.startswith('stale'):
    p=paths[int(key[-1])]
    shutil.copyfile(old/'arms/base'/p,p)
Path(decl).write_text(compact(dict(d,base=base)))
commit(key)
run('plan',0)
code=2 if key.startswith('stale') or key=='missing' else 1 if key in ['caller','both'] else 0
run('check',code)
doc=json.loads(Path(evidence).read_bytes())
boundary=doc['boundary']
for side in ('base','step'):
    assert boundary[side]['caller']['exit']==boundary[side]['callee']['exit']==0
    assert 'pass 19' in boundary[side]['callee']['output']
if code==2:
    assert doc['open'] and 'gap' in boundary['step']
    assert 'cases' not in boundary['step']
else:
    assert doc['open']==[],doc['open']
    assert len(boundary['step']['cases'])==4
    if code==1: assert boundary['differences']==[[i,1] for i in range(4)]
    if key=='both':
        for a,b in zip(boundary['base']['cases'],boundary['step']['cases']):
            assert a['events'][3]!=b['events'][3] and a['events'][4:]==b['events'][4:]
if code:
    run('record',1)
    assert not Path(ledger).exists()
else:
    run('record',0)
    commit('Publish')
    run('guard',0)
print(key,'verified',flush=True)
