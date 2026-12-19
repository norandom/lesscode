from execute import *
from hashlib import sha256
import shutil
record=['record','--declaration',d]
guard=['guard','--branch','main','--revision']
def snapshot():
    git('add','-f','evidence','verdict','ledger')
    commit=git('commit-tree',git('write-tree'),'-p','HEAD','-m','evidence')
    git('read-tree','HEAD')
    return commit
def digest(path):
    return sha256(path.read_bytes()).hexdigest()
def rebound():
    verdict=read(v)
    verdict['manifest_sha256']=digest(e)
    put(v,verdict)
def reject(label,msg,row=None):
    print('challenge',label)
    assert not ledger.exists()
    call(record,1,msg)
    assert not ledger.exists()
    # Submitted object only. Neither reader may publish it.
    ledger.write_bytes(row or b'{"date":"2026-12-19","result":"accepted"}\n')
    prior=digest(ledger)
    commit=snapshot()
    call(guard+[commit],1,msg)
    assert digest(ledger)==prior
    ledger.unlink()
    for path in [e,v]:
        (result/(label+'.'+path.name)).write_bytes(path.read_bytes())
def restore(label):
    for path in [e,v]:path.write_bytes((result/(label+'.'+path.name)).read_bytes())
def publish(label):
    assert not ledger.exists()
    call(record,0,'recorded as accepted')
    row=ledger.read_bytes()
    assert len(row.splitlines())==1
    call(record,0,'recorded already as accepted')
    assert ledger.read_bytes()==row
    commit=snapshot()
    count=len(list(Path('raw').glob('*/*.events')))
    call(guard+[commit],0,'main: accepted')
    assert count==len(list(Path('raw').glob('*/*.events')))
    (result/(label+'.ledger')).write_bytes(row)
    ledger.unlink()
    return row,commit
def partial():
    reject('open','partial observation has open obligations')
    bad=read(e)
    bad['invocation'].update(status='complete',open=[])
    put(e,bad)
    rebound()
    reject('false-completion','inconsistent invocation')
    restore('partial')
def first():
    check('first',0)
    row,commit=publish('first')
    plan=work/'obligation.json'
    plan.rename(work/'hold')
    call(['check','--declaration',d,'--work',str(work)],3,'stale plan')
    assert read(select())['status']=='incomplete'
    reject('interrupted','interrupted check',row)
    (work/'hold').rename(plan)
def final():
    check('final',0)
    assert read(v)['comparison']['run']!=read(result/'first.verdict')['comparison']['run']
    restore('first')
    reject('stale','attempt or worker changed',(result/'first.ledger').read_bytes())
    restore('final')
    for label,msg in [('mixed','attempt or worker changed'),('version','inconsistent invocation'),
                      ('source','stale selection'),('missing','inconsistent invocation')]:
        bad=read(e)
        if label=='mixed':bad['observations']['base']=read(result/'first.evidence')['observations']['base']
        if label=='version':bad['invocation']['schema']='uls-shared-v0'
        if label=='source':bad['plan']['step']='0'*64
        if label=='missing':bad['observations']['step']['worker']['invocations'][0]['states'].pop()
        put(e,bad)
        rebound()
        reject(label,msg)
        restore('final')
    row,commit=publish('final')
    here=repo.parent/(lang+'-fresh')
    sp.run(['git','init','-b','main',str(here)],check=True)
    shutil.copytree(repo/'.git/objects',here/'.git/objects',dirs_exist_ok=True)
    original=Path.cwd()
    sp.run(['git','update-ref','refs/heads/main',git('rev-parse','HEAD')],cwd=here,check=True)
    sp.run(['git','read-tree','-u','--reset','HEAD'],cwd=here,check=True)
    assert not (here/'.git/lesscode').exists()
    call(record+['--repo',str(here)],1,'no expected attempt')
    call(guard+[commit,'--repo',str(here)],1,'no expected attempt')
    assert not (here/'ledger').exists()
    (result/'final.commit').write_text(commit)
if __name__=='__main__':
    partial()
    first()
    final()
