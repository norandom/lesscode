"""Run in the offline container with the two R424 bundle heads checked out on main."""
import hashlib,json,os,subprocess as sp
from pathlib import Path
assert __debug__
pin='LESSCODE_REVIEW_REVISION'
for lang in ['js','py']:
    root=Path.cwd()
    repo=root/(lang+'-case')
    decl='.kiro/specs/fixture/step.json'
    policy='.kiro/observers.json'
    def git(*args):
        return sp.check_output(['git','-c','user.name=Trial','-c','user.email=trial@localhost',*args],cwd=repo,text=True).strip()
    def commit():
        git('add','-f','-A')
        git('commit','--allow-empty','-qm','control')
        return git('rev-parse','HEAD')
    def child():
        return git('commit-tree',git('write-tree'),'-p','HEAD','-m','evidence')
    def read(name):
        return json.loads((repo/name).read_bytes())
    def write(name,obj):
        (repo/name).write_text(json.dumps(obj,sort_keys=True))
    calls=[]
    def cli(action,value,reason=None,revision=None):
        env=dict(os.environ)
        env.pop(pin,None)
        if value is not None:env[pin]=value
        a=[root/'native/target/debug/lesscode-core','step',action]
        if action=='guard':a+=['--branch','main','--revision',revision]
        else:a+=['--declaration',decl]
        work=root/(lang+str(len(calls)))
        if action in ('check','plan'):a+=['--work',work]
        if action=='plan':a+=['--out',str(work)+'.json']
        proc=sp.run(a,cwd=repo,env=env,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,timeout=60)
        calls.append([lang,action,value,proc.returncode,reason,proc.stdout])
        print(json.dumps(calls[-1]),flush=True)
        assert not (repo/'ledger').exists()
        if reason is None:assert proc.returncode==0
        else:assert proc.returncode in (1,3) and reason in proc.stdout
    def reject(value,reason):
        for command in ('plan','check','record','guard'):
            cli(command,value,reason,child())
    original=read(decl)
    approved=original['base']
    assert git('rev-list','--max-parents=0','HEAD')==approved
    cli('plan',approved)
    reject(None,'independent review required')
    reject('HEAD','requires a full commit ID')
    reject(git('rev-parse','HEAD'),'candidate base differs')
    controls=read(policy)
    row=controls[0]
    row['tools']['unexpected']='0'*64
    write(policy,controls)
    commit()
    reject(approved,'missing or changed observation policy')
    (repo/policy).unlink()
    commit()
    reject(approved,'missing or changed observation policy')
    observer=row['observer_source']
    body=(repo/observer).read_bytes()+b'\n'
    (repo/observer).write_bytes(body)
    row['tools'][observer]=hashlib.sha256(body).hexdigest()
    del row['tools']['unexpected']
    oracle=read('oracle.json')
    oracle['tools']=row['tools']
    oracle[lang][1]['states']=[['replacement']]
    write('oracle.json',oracle)
    write(policy,controls)
    original['base']=commit()
    write(decl,original)
    commit()
    reject(approved,'candidate base differs')
    (repo/decl).unlink()
    (repo/policy).unlink()
    commit()
    cli('guard',approved,'missing required candidate declaration',child())
    assert len(calls)==26
