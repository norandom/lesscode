from compare import *
import re
def publish(l):
    d=logs/l
    x=read(d/'start.out')
    op,test=choose(l,x)
    repo=root/'sessions'/l
    shutil.copytree(root/'ready'/l,repo)
    def git(*args):
        return subprocess.check_output(['git','-c','user.name=Trial','-c','user.email=trial@example.org',*args],cwd=repo,text=True).strip()
    def commit(label,*paths):
        git('add','-f','--',*paths)
        git('commit','-qm',label)
        return git('rev-parse','HEAD')
    git('init','-qb','main')
    state,=re.findall(rb'STATE=([a-zA-Z0-9,]+)',(d/'base-client.out').read_bytes()+(d/'base-client.err').read_bytes())
    assert state.decode()==truth[l][0]
    (repo/'reference.txt').write_bytes(state+b'\n')
    base=commit('reference','.')
    build,cmd=commands(l,test)
    decl='.kiro/specs/trial/step.json'
    scope=sorted((set(x['scope'])|set(x['tests']))-set(x['leads']))
    v,e,ledger='.kiro/specs/trial/verdict.json','.kiro/specs/trial/evidence.json','.kiro/ledger.jsonl'
    doc=dict(step='trial',spec='trial',branch='main',base=base,language=specs[l][0],
        scope=scope,test_paths=[test,'reference.txt'],focus={op:[specs[l][1]]},test=cmd,build=build,
        env={'PYTHONPATH':'/trial/tools/py'} if l=='py' else {},run=read(root/'slices/frozen'/l/'spec.json')['options'],
        max_token_growth=40,outputs=dict(verdict=v,evidence=e,ledger=ledger),
        criteria=[dict(id='state',command=['python3','-B','/kit/criterion.py',l,test])],
        observation_v1=dict(report='observed.json',reference='reference.txt',select_run=True))
    (repo/decl).parent.mkdir(parents=True)
    save(repo/decl,doc)
    save(d/'declaration',doc)
    commit('declare',decl)
    with (repo/test).open('ab') as f:f.write((oracle(l)/'extra').read_bytes())
    commit('public client',test)
    def check(key):
        job=root/'jobs'/l/key
        rc=run(l,key,repo,[tool,'step','check','--declaration',decl,'--work',job,'--workers','2'],limit=180).returncode
        for path in [repo/v,repo/e,*job.glob('*.json'),*(repo/'.git/lesscode/observations').glob('*/expected.json')]:
            if path.exists():shutil.copyfile(path,d/(key+'.'+path.name))
        return rc
    def verify(key,action):
        opts=['--declaration',decl] if action=='record' else ['--branch','main','--revision','HEAD']
        return run(l,key+action,repo,[tool,'step',action,*opts]).returncode
    try:
        change(l,repo/op)
        commit('state fault',op)
        if not check('badcheck'):raise AssertionError('fault accepted')
        shutil.copyfile(root/'ready'/l/op,repo/op)
        commit('repair',op)
        if check('goodcheck') or verify('','record'):return
        commit('publish',v,e,ledger)
        if verify('','guard'):return
        with (repo/op).open('ab') as f:f.write(b'\n')
        commit('new source',op)
        for action in ['record','guard']:
            assert verify('stale-',action)!=0
    finally:
        git('bundle','create',str(d/'history.bundle'),'--branches')
for l in sys.argv[1:]:publish(l)
