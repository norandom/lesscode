def altered(case,repair):
    git('branch','-m','main','saved')
    git('switch','-qc','main')
    if case=='declaration':
        doc=read(repo/decl)
        doc['observation_v1']['worker']['events']=[]
        path=repo/decl
        save(path,doc)
    elif case=='plan':
        path=repo/'derive.json'
        path.write_bytes(path.read_bytes()+b'\n')
    else:
        path=repo/'boundary/src'
        launch=path/'bin/uuid'
        launch.write_text(launch.read_text().replace("import '../uuid-bin.js';",
            "process.argv[3] = '!' + process.argv[3];\nawait import('../uuid-bin.js');"))
        if case=='pair':
            ts=path/'uuid-bin.ts'
            ts.write_text(ts.read_text().replace('const name = args.shift();',
                "const name = args.shift()?.replace(/^!/, '');",1))
    candidate=commit(case,str(path))
    assert git('rev-parse','main')==candidate
    rc=check(case,ULS_REPAIR_OF=repair)
    git('branch','-m',case+'-control')
    git('branch','-m','saved','main')
    git('switch','-q','main')
    if case in ('pair','launcher'):
        assert read(d/(case+'.expected.json'))['candidate']==candidate and rc==1
    else:assert rc==3
def simultaneous(fault):
    from concurrent.futures import ThreadPoolExecutor
    state,=(repo/'.git/lesscode/observations').glob('*/expected.json')
    before=read(state)['run']
    with ThreadPoolExecutor(1) as pool:
        future=pool.submit(check,'first',ULS_REPAIR_OF=fault)
        for i in range(500):
            time.sleep(.02)
            if state.exists() and read(state)['run']!=before and read(state)['candidate']:break
        else:raise AssertionError('writer did not start')
        writer=read(state)
        assert writer['status']=='incomplete'
        code=check('competing',ULS_REPAIR_OF=fault)
        assert code==3 and read(state)['run']==writer['run']
        assert future.result()==0 and read(state)['run']==writer['run']
def publish(op,fault):
    rc=check('repair',ULS_REPAIR_OF=fault)
    if rc!=0:
        assert rc==2
        commit('open result',v,e)
        both('open-',1)
        return
    assert read(d/'repair.verdict.json')['repair']['run']==fault
    for case in ['missing','mixed']+(['earlier'] if l=='js' else []):challenge(case)
    pub('','record',0)
    rev=commit('publish',v,e,ledger)
    pub('','guard',0)
    if l=='js':
        copy=root/'clone'
        git('clone','-q',str(repo),str(copy))
        both('clone-',1,rev,copy)
        private,=(repo/'.git/lesscode/observations').glob('*/'+fault+'.json')
        private.rename(private.with_suffix('.saved'))
        try:both('no-fault-',1,rev)
        finally:private.with_suffix('.saved').rename(private)
        path=repo/'reference.txt'
        data=path.read_bytes()
        path.write_bytes(data+b'\n')
        try:assert check('dirty',ULS_REPAIR_OF=fault)==3
        finally:path.write_bytes(data)
        assert read(d/'dirty.expected.json')['status']=='incomplete'
        both('revoked-',1,rev)
    with (repo/op).open('ab') as f:f.write(b'\n')
    commit('stale source',op)
    both('stale-',1)
def main():
    op=setup()
    change(l,repo/op)
    commit('state fault',op)
    assert check('fault')==1
    fault=read(d/'fault.expected.json')['run']
    assert read(d/'fault.verdict.json')['fault']['run']==fault
    shutil.copyfile(root/'ready'/l/op,repo/op)
    commit('exact repair',op)
    if l=='js':
        for case in ['declaration','plan','launcher','pair']:altered(case,fault)
        assert check('wrong',ULS_REPAIR_OF=read(d/'pair.expected.json')['run'])==3
        assert check('absent',ULS_REPAIR_OF='0'*64)==3
        for key in ['events','interference']:
            assert check(key,ULS_REPAIR_OF=fault,CHALLENGE=key)==2
        simultaneous(fault)
    if l=='ts':
        assert check('loaded',ULS_REPAIR_OF=fault,CHALLENGE='loaded')==2
    publish(op,fault)
if __name__=='__main__':
    try:main()
    finally:
        if (repo/'.git/refs/heads/main').exists():git('bundle','create',str(d/'history.bundle'),'--branches')
