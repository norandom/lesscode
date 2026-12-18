from measure import *
from compare import change
import uuid
l=sys.argv[1]
repo=root/'sessions'/l
d=logs/l
old=root/'sealed/logs'/l
decl='.kiro/specs/trial/step.json'
v,e,ledger='.kiro/specs/trial/verdict.json','.kiro/specs/trial/evidence.json','.kiro/ledger.jsonl'
def git(*args):
    return subprocess.check_output(['git','-c','user.name=Trial','-c','user.email=trial@example.org',*args],cwd=repo,text=True).strip()
def commit(label,*paths):
    git('add','-f','--',*paths)
    git('commit','-qm',label)
    return git('rev-parse','HEAD')
def check(key):
    job=root/'jobs'/l/key
    p=run(l,key,repo,[tool,'step','check','--declaration',decl,'--work',job,'--workers','1'],limit=240)
    files=[repo/v,repo/e,*job.glob('*.json'),*(repo/'.git/lesscode/observations').glob('*/expected.json')]
    for path in files:
        if path.exists():shutil.copyfile(path,d/(key+'.'+path.name))
    for f in job.glob('*-run/first-run-*.log'):shutil.copyfile(f,d/(key+'.'+f.parent.name+'.'+f.name))
    print((p.stdout+p.stderr)[-280:])
    return p.returncode
def pub(key,action,expected,revision='HEAD',cwd=repo):
    opts=['--declaration',decl] if action=='record' else ['--branch','main','--revision',revision]
    p=run(l,key+action,cwd,[tool,'step',action,*opts])
    assert p.returncode==expected and b'not a step' not in p.stdout,(key,action,p.stdout,p.stderr)
def both(key,expected,rev='HEAD',cwd=repo):
    for action in ['record','guard']:pub(key,action,expected,rev,cwd)
def setup():
    lang,name=specs[l]
    w=root/'ready'/l
    x=scan(l,'start',w)
    op,test=pair(x)
    run(l,'raw',root,[tool,'deconvolute','amplify',root/'fresh'/l,lang,name],PATH='/missing')
    run(l,'derive',root,[tool,'deconvolute','amplify',w,lang,name,x['snapshot']],PATH='/missing')
    for f in ['raw.out','start.out','derive.out']:assert (old/f).read_bytes()==(d/f).read_bytes(),f
    a=read(d/'derive.out')
    frozen=read(old/'frozen')
    assert sha(d/'derive.out')==frozen['plan'] and sha(old/'check')==frozen['check']
    shutil.copytree(w,repo)
    git('init','-qb','main')
    shutil.copyfile(d/'derive.out',repo/'derive.json')
    (repo/'reference.txt').write_text(frozen['value']+'\n')
    save(repo/'worker.json',dict(l=l,op=op,test=test,entry=x['entry']))
    append(repo,test,checked(a,frozen['value']))
    events=[]
    for i,(_,_,n) in enumerate(a['cases']):
        if i and l=='java':events+=[x['entry']['marker']]*3
        events+=['SITE_IN_'+str(i)]+[x['entry']['marker']]*n+['SITE_OUT_'+str(i)]
    support=['observe.py','runner.sh','trace.mjs','controls.py','measure.py','common.py']
    adapter=hashlib.sha256(b''.join((Path('/kit')/s).read_bytes() for s in support)).hexdigest()
    rule=dict(plan=frozen['plan'],op=op,pack=x['pack'],snapshot=x['snapshot'],adapter=adapter,
              events=events,files={k:sha(repo/k) for k in [op,test]})
    tests=[test,'reference.txt','derive.json','worker.json']
    if l=='js':
        shutil.copytree(root/'frozen/base',repo/'boundary')
        tests+=['boundary/']
        args=['v3','example.com','URL']
        reply=str(uuid.uuid3(uuid.NAMESPACE_URL,'example.com'))+'\n'
        rule['cross']=[args,args,reply,reply]
    base=commit('protected reference','.')
    build,cmd=commands(l,test)
    doc=dict(step='trial',spec='trial',branch='main',base=base,language=lang,
        scope=sorted((set(x['scope'])|set(x['tests']))-{test}),test_paths=tests,
        focus={op:[name]},test=cmd,build=build,env={'PYTHONPATH':'/trial/tools/py'} if l=='py' else {},
        run=read(root/'slices/frozen'/l/'spec.json')['options'],max_token_growth=40,
        outputs=dict(verdict=v,evidence=e,ledger=ledger),
        criteria=[dict(id='state',command=['python3','-B','/kit/observe.py'])],
        observation_v1=dict(report='unused.json',reference='reference.txt',select_run=True,worker=rule))
    (repo/decl).parent.mkdir(parents=True)
    save(repo/decl,doc)
    save(d/'declaration',doc)
    commit('declare',decl)
    return op
def save_pair(key):
    for path in [v,e]:shutil.copyfile(d/(key+'.'+Path(path).name),repo/path)
def challenge(key):
    head=git('rev-parse','HEAD')
    git('switch','-qc',key)
    if key=='missing':(repo/e).unlink()
    if key=='mixed':
        report=read(repo/e)
        obs=report['criteria'][0]['observation']
        obs['step']=read(d/'first.evidence.json')['criteria'][0]['observation']['step'] if l=='js' else obs['base']
        save(repo/e,report)
        verdict=read(repo/v)
        verdict['observation_sha256']=sha(repo/e)
        save(repo/v,verdict)
    if key=='earlier':save_pair('first')
    pub(key+'-','record',1)
    assert not (repo/ledger).exists()
    commit(key,v,*([e] if key!='missing' else []))
    git('switch','-q','main')
    assert git('rev-parse','HEAD')==head
    save_pair('repair')
    pub(key+'-','guard',1,key)
def main():
    op=setup()
    change(l,repo/op)
    commit('state fault',op)
    assert check('fault')==1
    shutil.copyfile(root/'ready'/l/op,repo/op)
    commit('exact repair',op)
    if l=='js':
        from crossing import controls
        controls(repo,d,decl,git,commit,check)
        assert check('first')==0
    rc=check('repair')
    if rc!=0:
        assert rc==2
        commit('open result',v,e)
        both('open-',1)
        return
    for case in ['missing','mixed']+(['earlier'] if l=='js' else []):challenge(case)
    pub('','record',0)
    rev=commit('publish',v,e,ledger)
    pub('','guard',0)
    if l=='js':
        copy=root/'clone'
        git('clone','-q',str(repo),str(copy))
        both('clone-',1,rev,copy)
        path=repo/'reference.txt'
        data=path.read_bytes()
        path.write_bytes(data+b'\n')
        try:assert check('dirty')==3
        finally:path.write_bytes(data)
        assert read(d/'dirty.expected.json')['status']=='incomplete'
        both('revoked-',1,rev)
    with (repo/op).open('ab') as f:f.write(b'\n')
    commit('stale source',op)
    both('stale-',1)
if __name__=='__main__':
    try:main()
    finally:
        if (repo/'.git/refs/heads/main').exists():git('bundle','create',str(d/'history.bundle'),'--branches')
