from actions import *
from variants import fix
pin=read(Path('/kit/review.json'))[specs[l][0]]
doc=pin['doc']
base=doc['base']
op=doc['observation_v1']['worker']['op']
def create():
    seed=root/l
    def g(*args):
        return subprocess.check_output(['git','-c','user.name=Trial','-c','user.email=trial@example.org',*args],cwd=seed,text=True).strip()
    g('switch','-qc','producer',base)
    g('branch','-m','main','prior')
    g('branch','-m','main')
    assert set(g('ls-files').splitlines())==set(pin['tree'])
    (seed/decl).parent.mkdir(parents=True,exist_ok=True)
    save(seed/decl,doc)
    g('add','-f',decl)
    g('commit','-qm','declare reviewed trial')
    original=(seed/op).read_bytes()
    change(l,seed/op)
    fault=(seed/op).read_bytes()
    g('commit','-qam','protected fault')
    repair=fix(l,original)
    assert repair!=original and repair!=fault
    (seed/op).write_bytes(repair)
    g('commit','-qam','alternate repair')
    g('bundle','create',str(d/'input.bundle'),'main')
    subprocess.run(['git','clone','-qb','main',d/'input.bundle',repo],check=True)
    assert git('rev-parse','HEAD~~~')==base and not git('status','--porcelain')
    assert not (repo/'.git/lesscode').exists()
    save(d/'initial',dict(head=git('rev-parse','HEAD'),parent=git('rev-parse','HEAD^'),
         base=base,files=git('ls-files').splitlines(),local=False))
def control(name):
    git('branch','-m','main','future')
    git('switch','-qc','main','future^')
    if name=='extra':
        path='extra.txt'
        (repo/path).write_text('unexpected input\n')
    else:
        path=decl
        alt=read(repo/path)
        if name=='omit':alt['test_paths'].remove('worker.json')
        if name=='policy':alt['observation_v1']['reviewed']='0'*64
        if name=='weaker':alt['max_token_growth']+=1
        save(repo/path,alt)
    commit(name,path)
    assert check(name)==3
    git('branch','-m',name)
    git('switch','-q','future')
    git('branch','-m','main')
def replay():
    git('branch','-m','main','future')
    git('switch','-qc','main','future^')
    assert check('fault')==1
    assert read(d/'fault.expected.json')['handoff']['candidate']==git('rev-parse','HEAD')
    git('merge','--ff-only','-q','future')
def crossing():
    git('branch','-m','main','future')
    git('switch','-qc','main','future^^')
    path=repo/'boundary/src'
    launch=path/'bin/uuid'
    launch.write_text(launch.read_text().replace("import '../uuid-bin.js';",
        "process.argv[3] = '!' + process.argv[3];\nawait import('../uuid-bin.js');"))
    ts=path/'uuid-bin.ts'
    ts.write_text(ts.read_text().replace('const name = args.shift();',
        "const name = args.shift()?.replace(/^!/, '');",1))
    commit('compensated crossing',str(path))
    git('restore','--source=future^','--',op)
    commit('same state fault with different crossing',op)
    assert check('other')==1
    git('restore','--source=future','--',op)
    commit('repair with changed request',op)
    assert check('pair')==1 and read(d/'pair.verdict.json')['reasons']==['crossing changed']
    git('branch','-m','changed-crossing')
    git('switch','-q','future')
    git('branch','-m','main')
def ambiguous():
    state,=(repo/'.git/lesscode/observations').glob('*/expected.json')
    duplicate=read(d/'fault.expected.json')
    key='1'*64
    duplicate['run']=duplicate['handoff']['run']=key
    path=state.parent/(key+'.json')
    assert not path.exists()
    save(path,duplicate)
    try:assert check('ambiguous')==3
    finally:path.unlink()
def legacy():
    for verb,args in [('record',['--declaration',decl]),('guard',['--branch','main','--revision','HEAD'])]:
        p=run(l,'old-'+verb,repo,[root/'tools/old','step',verb,*args])
        assert p.returncode==3 and b'unknown field ' in p.stderr+p.stdout and b'reviewed' in p.stdout+p.stderr
def publish():
    rc=check('repair')
    s=read(d/'repair.expected.json')
    r=read(d/'repair.verdict.json')
    print(l,rc,s['status'],r['reasons'])
    assert r['repair']==read(d/'fault.expected.json')['handoff']
    assert read(d/'repair.evidence.json')['revision']==git('rev-parse','HEAD')
    if rc!=0:
        assert rc in (1,2)
        commit('open result',v,e)
        both('open-',1)
        legacy()
        return
    assert s['status']=='observed'
    pub('','record',0)
    rev=commit('publish',v,e,ledger)
    pub('','guard',0)
    before=sha(repo/ledger)
    legacy()
    clone=root/'clones'/l
    git('clone','-q',str(repo),str(clone))
    assert not (clone/'.git/lesscode').exists()
    both('fresh-',1,rev,clone)
    with (repo/op).open('ab') as f:f.write(b'\n')
    commit('stale input',op)
    both('stale-',1)
    assert sha(repo/ledger)==before
def main():
    create()
    assert check('unreplayed')==3
    for name in ['omit','policy','weaker','extra']:control(name)
    replay()
    if l=='js':
        ambiguous()
        crossing()
    publish()
if __name__=='__main__':
    try:main()
    finally:
        if (repo/'.git/refs/heads/main').exists():git('bundle','create',str(d/'history.bundle'),'--branches')
