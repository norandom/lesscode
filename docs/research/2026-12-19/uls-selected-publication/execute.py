import json, os, sys, time, subprocess as sp
from pathlib import Path
import inputs as f
assert __debug__
lang=sys.argv[1]
repo=Path('/trial')/lang
work=Path('/trial')/(lang+'-plan')
result=Path('/trial')/(lang+'-results')
d='.kiro/specs/fixture/step.json'
step=['/trial/core','step']
ledger=repo/'ledger'
e=repo/'evidence'
v=repo/'verdict'
def git(*args):
    return sp.check_output(['git',*args],cwd=repo,stderr=sp.STDOUT).decode().strip()
def put(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,sort_keys=True,ensure_ascii=False,separators=(',',':')))
def read(path):
    return json.loads(path.read_bytes())
def call(cmd,rc=0,contains='',env=None):
    cmd=step+cmd
    start=time.time()
    print('start',start,*cmd,flush=True)
    run=sp.run(cmd,cwd=repo,stdout=sp.PIPE,stderr=sp.STDOUT,env=env)
    log=run.stdout.decode()
    with (result/'calls.jsonl').open('a') as file:
        print(json.dumps([cmd,start,time.time(),run.returncode,log]),file=file)
    print('exit',run.returncode,log[-220:],flush=True)
    assert run.returncode in (rc if isinstance(rc,list) else [rc]) and contains in log, log
    return log
def select():
    return next((repo/'.git/lesscode/attempts').glob('*/expected.json'))
def change(label,text):
    (repo/f.source).write_text(text)
    (repo/f.test).write_text(f.protected)
    git('add','-f',d,f.source,f.test)
    git('commit','-qm',label)
    call(['plan','--declaration',d,'--work',str(work),'--out',str(result/(label+'.plan'))])
def check(label,rc):
    env=dict(os.environ)
    if label=='partial':env['TRIAL_DROP']='1'
    call(['check','--declaration',d,'--work',str(work)],rc)
    for x in [e,v,select()]:
        (result/(label+'.'+x.name)).write_bytes(x.read_bytes())
    return read(select())['run']
def init():
    result.mkdir()
    git('init','-b','main')
    git('config','user.name','Lesscode fixture')
    git('config','user.email','fixture@localhost')
    (repo/f.alternate).write_text(f.fault)
    actual='python' if f.py else 'javascript'
    method='relative_seek' if f.py else 'enqueue'
    metadata='pyproject.toml' if f.py else 'package.json'
    ids=dict(step='fixture',branch='main',observer='uls-351')
    review=dict(**ids,schema=1,sources=[f.source,f.alternate],tests=[f.test],
        build_inputs=[metadata],tools=read(Path('oracle.json'))['tools'],observer_source=metadata,
        projection=f.source,pairs=[dict(component=lang,location=f.source,language=actual,
                                        crossing=False,observations=['ordered-state'])])
    put(repo/'.kiro/observers.json',[review])
    git('add','-f','.')
    git('commit','-qm','original')
    put(repo/d,dict(**ids,spec='fixture',language=actual,base=git('rev-parse','HEAD'),
        scope=[f.source],focus={f.source:[method]},test_paths=[f.test],test=['python','/trial/probe.py',lang],
        outputs=dict(ledger='ledger',evidence='evidence',verdict='verdict')))
def sequence():
    init()
    change('fault',f.fault)
    fault=check('fault',1)
    change('second',f.intervening)
    second=check('second',1)
    assert read(e)['witness']['root']==fault
    change('repair',f.original)
    path=select().parent/'last-refusal'
    assert path.read_text()==second
    path.write_text('a'*64)
    call(['check','--declaration',d,'--work',str(work)],3,'missing refusal')
    path.write_text(second)
    check('partial',2)
    assert read(e)['invocation']['status']=='partial'
    assert read(e)['history']['first']['id']==fault
    assert read(e)['history']['latest']['id']==second
if __name__=='__main__':sequence()
