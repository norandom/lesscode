from pathlib import Path
import sys,os,subprocess,json,hashlib
core,lang,store=sys.argv[1:]
py=lang=='py'
positive=os.getenv('POSITIVE')
assert positive in (None,'unchanged','equivalent')
home=Path('/trial')
repo=home/store/lang
repo.mkdir(parents=True)
os.chdir(repo)
def git(*args):
    return subprocess.check_output(['git','-c','user.name=case','-c','user.email=case@example.invalid',*args])
def blob(rev,name):
    return git('-C',str(home/(lang+'-case')),'show',rev+':'+name)
def hashbytes(raw):return hashlib.sha256(raw).hexdigest()
def digest(file):return hashbytes(Path(file).read_bytes())
def compact(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))
revs=git('-C',str(home/(lang+'-case')),'rev-list','--reverse','HEAD').decode().splitlines()
base,pin,fault,second,eq=revs[:5]
archive=git('-C',str(home/(lang+'-case')),'archive',base)
subprocess.run(['tar','xf','-'],input=archive,check=True)
git('init','-qb','main')
decl='.kiro/specs/fixture/step.json'
d=json.loads(blob(pin,decl))
del d['base']
source=d['scope'][0]
test=d['test_paths'][0]
Path('original.py').write_bytes((home/'original.py').read_bytes())
tools=['/usr/bin/python3','original.py']
if py:tools+=['capture_worker.py','/trial/rt/pip/pytest/__init__.py','/trial/rt/pip/xdist/plugin.py']
else:tools+=['watch.cjs','/trial/rt/node','/trial/node_modules/ava/cli.js']
d.update(observer='ordered-state-v1',test=tools[:2]+[lang],run=dict(timeout_floor_s=20,timeout_ceiling_s=60,workers=1))
p=json.loads(Path('.kiro/observers.json').read_bytes())[0]
if not py:d['scope']=sorted(p['sources'])
p.update(observer=d['observer'],schema=2,observer_source='original.py',projection='review.json',tools={n:digest(n) for n in tools})
Path('.kiro/observers.json').write_text(compact([p]))
oracle=json.loads(Path('oracle.json').read_bytes())[lang][1]
contract=dict(source=source,test=test,entry='test_relative_seek' if py else 'undefined occupancy',
    provider='relative_seek' if py else 'enqueue',input=1 if py else 'undefined',initial='fresh',states=oracle['states'],
    mutant_states=[[None,0,None],[None,0,None]] if py else [[False,False,0,None],[False,False,0,None]], assumptions=['one named worker test'],mutation=1,declaration_sha256=hashbytes(compact(d).encode()),regression_sha256=oracle['test'])
assert oracle['test']==hashbytes(blob(pin,test))
Path('review.json').write_text(compact(contract))
def commit(title,*files):
    git('add','-f','--',*files)
    git('commit','-qm',title)
if positive:
    # Freeze the existing regression in the review for both positive arms.
    Path(test).write_bytes(blob(pin,test))
commit('review','.')
d['base']=os.environ['LESSCODE_REVIEW_REVISION']=git('rev-parse','HEAD').decode().strip()
Path(decl).parent.mkdir(parents=True,exist_ok=True)
Path(decl).write_text(compact(d))
Path(test).write_bytes(blob(pin,test))
commit('protect',decl,test)
stages=[('fault',fault),('second',second),('repair',base)]
if positive:
    stages=[(positive,eq if positive=='equivalent' else base)]
for stage,rev in stages:
    updated=blob(rev,source)
    if stage=='equivalent' and not py:
        # The archived extra parentheses increase syntax cost. Rename the local instead.
        start,body=blob(base,source).split(b'\n\tenqueue(')
        method,end=body.split(b'\n\tdequeue(')
        assert method.count(b'node')==5 and b'queuedNode' not in method
        updated=start+b'\n\tenqueue('+method.replace(b'node',b'queuedNode')+b'\n\tdequeue('+end
    if stage!='unchanged':
        assert updated!=Path(source).read_bytes()
        Path(source).write_bytes(updated)
        commit(stage,source)
    work=repo.parent/(lang+'-'+stage)
    for op in ('plan','check'):
        args=[core,'step',op,'--declaration',decl,'--work',str(work)]
        if op=='plan':args+=['--out',str(work)+'.plan']
        r=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        print(lang,stage,op,r.returncode,r.stdout[-800:],flush=True)
        if r.returncode==3:sys.exit(1)
        if positive:assert r.returncode==0
    doc=json.loads(Path('evidence').read_bytes())
    Path(str(work)+'.check').write_text(compact(doc))
    print('open',doc['open'],flush=True)
    if positive:assert not doc['open'] and doc['invocation']['status']=='complete'
    elif stage!='repair':assert 'first' in doc
    else:assert not doc['open'] and len(doc['controls'])==2
if os.getenv('EXPECTED')=='0':
    for _ in range(2):
        subprocess.run([core,'step','record','--declaration',decl],check=True)
    assert len(Path('ledger').read_text().splitlines())==1
    commit('evidence','ledger','verdict','evidence')
    subprocess.run([core,'step','guard','--branch','main','--revision','HEAD'],check=True)
    print(lang,'guard verified',flush=True)
