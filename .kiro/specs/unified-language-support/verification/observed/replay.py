"""Replay a published case in a disposable local clone, without private writer state."""
import sys,json,hashlib,subprocess,os
from pathlib import Path
assert __debug__
core,source,dest=map(Path,sys.argv[1:])
dest.mkdir(parents=True)
repo=dest/'fresh'
subprocess.run(['git','clone','-q','--no-local',str(source),str(repo)],check=True)
os.chdir(repo)
def git(*args):
    return subprocess.check_output(['git','-c','user.name=case','-c','user.email=case@example.invalid',*args],text=True).strip()
def move(rev):
    assert Path.cwd()==repo.resolve()
    git('reset','--keep',rev)
def command(cmd,expected,phase='',reason=''):
    args=[str(core),'step',cmd]
    if cmd=='guard':args+=['--branch','main','--revision','HEAD']
    else:args+=['--declaration',str(decl)]
    if cmd in ('check','plan'):args+=['--work',str(dest/phase)]
    if cmd=='plan':args+=['--out',str(dest/(phase+'.json'))]
    r=subprocess.run(args,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    (dest/(phase+'-'+cmd+'.log')).write_text(r.stdout)
    assert r.returncode==expected and reason in r.stdout,(cmd,r.returncode,r.stdout[-500:])
    print(phase,cmd,r.returncode,flush=True)
decl,=Path('.kiro/specs').glob('*/step.json')
d=json.loads(decl.read_text())
os.environ['LESSCODE_REVIEW_REVISION']=d['base']
out=d['outputs']
ledger,v,e=(Path(out[k]) for k in ('ledger','verdict','evidence'))
before=ledger.read_bytes()
doc=json.loads(e.read_bytes())
candidate=doc['plan']['candidate']
assert not Path('.git/lesscode').exists()
command('guard',1,'unselected','no expected attempt')
move(candidate)
assert not ledger.exists()
command('plan',0,'partial')
command('check',2,'partial','test change without a selected refusal')
partial=json.loads(e.read_bytes())
assert partial['invocation']['status']=='partial' and partial['open']==['test change without a selected refusal']
command('record',1,'partial','partial observation has open obligations')
assert not ledger.exists()
ledger.parent.mkdir(parents=True,exist_ok=True)
ledger.write_bytes(before)
git('add','-f',str(ledger),str(e),str(v))
git('commit','-qm','partial evidence control')
command('guard',1,'partial','partial observation has open obligations')
assert before==ledger.read_bytes()
move(candidate)
replayed=[]
for i,row in enumerate(doc['plan']['witnesses']):
    move(row['candidate'])
    phase='fault'+str(i)
    command('plan',0,phase)
    command('check',1,phase,'observable difference')
    witness=json.loads(v.read_bytes())['comparison']['handoff']['witnesses'][-1]
    assert all(witness[k]==row[k] for k in ('input','prior','initial','candidate','observed','reference','first','test','source'))
    assert witness['run']!=row['run']
    replayed.append(witness['run'])
move(candidate)
command('plan',0,'repair')
command('check',0,'repair')
fresh=json.loads(e.read_bytes())
assert set(fresh['controls'])==set(replayed)
command('record',0,'repair')
git('add','-f',str(ledger),str(e),str(v))
git('commit','-qm','replayed evidence')
command('guard',0,'repair')
print(json.dumps(dict(partial=partial['run'],original=doc['run'],new=fresh['run'],witnesses=replayed)),flush=True)
