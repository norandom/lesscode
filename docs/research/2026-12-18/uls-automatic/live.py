from actions import *
import signal,stat
prior=root/'prior/logs'/l
job=root/'jobs'/l
d.mkdir(parents=True,exist_ok=True)
state=repo/'.git/lesscode/observations'/hashlib.sha256(decl.encode()).hexdigest()
def snapshot():
    return dict(head=git('rev-parse','HEAD'),refs=git('show-ref','--head'),
        branch=git('symbolic-ref','HEAD'),index=sha(repo/'.git/index'),
        files={str(f.relative_to(repo)):[stat.S_IMODE(f.stat().st_mode),sha(f)]
               for f in repo.rglob('*') if '.git' not in f.relative_to(repo).parts and f.is_file()})
def retained():
    return sum(f.stat().st_size for f in state.rglob('*') if f.is_file()) if state.exists() else 0
def capture(key):
    s=read(state/'expected.json')
    save(d/(key+'.expected.json'),s)
    path=state/'results'/s['run']
    for f in path.glob('*.json'):shutil.copyfile(f,d/(key+'.'+f.name))
    for k,p in [(key,job/key),(key+'-parent',job/key/'historical')]:
        for f in p.glob('*.json'):shutil.copyfile(f,d/(k+'.'+f.name))
        for f in p.glob('*-run/first-run-*.log'):shutil.copyfile(f,d/(k+'.'+f.parent.name+'.'+f.name))
    if (path/'verdict.json').exists():
        proof=read(path/'verdict.json').get('repair')
        if proof:
            ident=proof['run']
            shutil.copyfile(state/(ident+'.json'),d/(key+'-parent.expected.json'))
            shutil.copyfile(state/'results'/ident/'verdict.json',d/(key+'-parent.verdict.json'))
    return s
def interrupted(cmd):
    t=time.time_ns()
    rows=list(map(json.loads,(d/'calls').read_text().splitlines()))
    assert sum(r[2]-r[1] for r in rows)<420e9 and len(rows)<40
    p=subprocess.Popen(cmd,cwd=repo,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
    reached=False
    try:
        until=time.monotonic()+360
        while p.poll() is None and time.monotonic()<until:
            if (job/'interrupt/base-config.json').exists():
                reached=True
                break
            time.sleep(.025)
    finally:
        if p.poll() is None:os.killpg(p.pid,signal.SIGKILL)
        stdout,stderr=p.communicate(timeout=10)
        (d/'interrupt.out').write_bytes(stdout)
        (d/'interrupt.err').write_bytes(stderr)
        with (d/'calls').open('a') as f:
            print(json.dumps(['interrupt',t,time.time_ns(),p.returncode,str(repo),list(map(str,cmd)),{}]),file=f)
    assert reached and p.returncode==-9
    return p.returncode
def automatic(key):
    before=snapshot()
    start=retained()
    cmd=[tool,'step','check','--declaration',decl,'--work',job/key,'--workers','1']
    try:
        if key=='interrupt':rc=interrupted(cmd)
        else:
            p=run(l,key,repo,cmd,limit=480)
            print((p.stdout+p.stderr)[-200:])
            rc=p.returncode
    finally:
        after=snapshot()
        save(d/(key+'.checkout'),[before,after,start,retained()])
        assert before==after,key
    s=capture(key)
    print(key,s['status'],retained()-start)
    return rc
def branch(label,rev):
    git('branch','-m','main','held')
    git('switch','-qc','main',rev)
    try:return automatic(label)
    finally:
        git('branch','-m','main',label)
        git('switch','-q','held')
        git('branch','-m','main')
def make(tree,*parents):
    args=['commit-tree',tree]
    for p in parents:args+=['-p',p]
    return git(*args,'-m','history control')
def controls():
    head=git('rev-parse','HEAD')
    h=git('rev-parse','HEAD^{tree}')
    fault=git('rev-parse','HEAD^')
    begin=git('rev-parse','HEAD^^')
    assert branch('missing',make(h,begin))==3
    assert branch('ambiguous',make(h,fault,begin))==3
    if l!='js':return
    git('fetch','-q',str(prior/'history.bundle'),
        'refs/heads/changed-crossing:refs/test/cross','refs/heads/policy:refs/test/wrong')
    assert branch('policy','refs/test/wrong')==3
    git('switch','-qc','bad-input',fault)
    (repo/'worker.json').write_bytes((repo/'worker.json').read_bytes()+b'\n')
    bad=commit('historical input changed','worker.json')
    git('switch','-q','main')
    assert branch('altered',make(h,bad))==3
    git('switch','-qc','equivalent',begin)
    op=read(repo/'worker.json')['op']
    with (repo/op).open('ab') as f:f.write(b'\n')
    equal=commit('different bytes without state difference',op)
    git('switch','-q','main')
    assert branch('equivalent-parent',make(h,equal))==3
    assert branch('pair','refs/test/cross')==1
    assert read(d/'pair.verdict.json')['reasons']==['crossing changed']
    assert git('rev-parse','HEAD')==head
def interruption():
    (repo/'stage-me').write_text('retain my index\n')
    git('add','stage-me')
    assert automatic('first')==0
    assert automatic('interrupt')==-9
    assert read(d/'interrupt.expected.json')['status']=='incomplete'
    both('revoked-',1)
    assert not (repo/v).exists() and not (repo/ledger).exists()
    git('restore','--staged','stage-me')
def publish():
    rc=automatic('repair')
    s=read(d/'repair.expected.json')
    r=read(d/'repair.verdict.json')
    print(l,rc,s['status'],r['reasons'])
    assert r['repair']==read(d/'repair-parent.expected.json')['handoff']
    assert not any((repo/f).exists() for f in [v,e,ledger])
    if rc!=0:
        assert rc in [1,2]
        both('open-',1)
        assert not (repo/ledger).exists()
        return
    assert s['status']=='observed'
    if l=='js':
        private=state/'results'/s['run']/'evidence.json'
        data=private.read_bytes()
        private.write_bytes((d/'first.evidence.json').read_bytes())
        try:pub('mixed-','record',1)
        finally:private.write_bytes(data)
        assert not any((repo/f).exists() for f in [v,e,ledger])
    pub('','record',0)
    for path in [v,e]:assert (repo/path).read_bytes()==(d/('repair.'+Path(path).name)).read_bytes()
    rev=commit('publish',v,e,ledger)
    pub('','guard',0)
    before=sha(repo/ledger)
    copy=root/'copies'/l
    git('clone','-q',str(repo),str(copy))
    both('fresh-',1,rev,copy)
    op=read(repo/'worker.json')['op']
    with (repo/op).open('ab') as f:f.write(b'\n')
    commit('stale input',op)
    both('stale-',1)
    assert sha(repo/ledger)==before
def main():
    subprocess.run(['git','clone','-qb','main',prior/'input.bundle',repo],check=True)
    assert not state.exists() and not git('status','--porcelain')
    assert git('rev-parse','HEAD')==read(prior/'initial')['head']
    (repo/'untouched').write_text('untracked local note\n')
    controls()
    if l=='js':interruption()
    publish()
if __name__=='__main__':
    try:main()
    finally:
        if (repo/'.git/refs/heads/main').exists():git('bundle','create',str(d/'history.bundle'),'--branches')
