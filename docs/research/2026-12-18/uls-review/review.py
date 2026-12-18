from actions import *
kit=Path('/kit')
base=read(kit/'roots.json')[l]
def history(repo,rev,*args):
    return subprocess.check_output(['git','--no-replace-objects','-C',repo,*args,rev],timeout=5)
def inventory(repo,rev):
    if not re.fullmatch('[a-f0-9]{40}',rev):raise ValueError('full object id required')
    assert history(repo,rev,'rev-parse','--verify').decode().strip()==rev
    lines=history(repo,rev,'ls-tree','-r').decode().splitlines()
    assert 0<len(lines)<=512
    tree={}
    for line in lines:
        meta,f=line.split('\t')
        mode,kind,oid=meta.split()
        assert kind=='blob' and mode in ['100644','100755'] and f not in tree
        tree[f]=oid
    return tree
def review():
    lang,name=specs[l]
    d.mkdir(parents=True,exist_ok=True)
    origin=root/l
    try:inventory(origin,'0'*40)
    except subprocess.CalledProcessError as err:assert err.returncode!=0
    else:raise AssertionError('missing revision resolved')
    tree=inventory(origin,base)
    work=root/'recovered'/l
    work.mkdir(parents=True)
    for f,oid in tree.items():
        path=work/f
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(history(origin,oid,'cat-file','blob'))
    plan=read(work/'derive.json')
    test=plan['site'][0]
    value=(work/'reference.txt').read_text().rstrip('\n')
    suffix=checked(plan,value).encode()
    full=(work/test).read_bytes()
    assert full.endswith(suffix)
    (work/test).write_bytes(full[:-len(suffix)])
    metadata=read(work/'worker.json')
    for f in ['derive.json','worker.json','reference.txt']:(work/f).unlink()
    if l=='js':(work/'boundary').rename(root/'endpoint')
    x=scan(l,'start',work)
    op,lead=pair(x)
    assert test==lead and dict(l=l,op=op,test=test,entry=x['entry'])==metadata
    assert set(tree)==set(x['files'])|{'derive.json','worker.json','reference.txt'}|{f for f in tree if f.startswith('boundary/')}
    assert run(l,'derive',root,[tool,'deconvolute','amplify',work,lang,name,x['snapshot']],PATH='/missing').returncode==0
    a=read(d/'derive.out')
    assert a==plan and (d/'derive.out').read_bytes()==history(origin,tree['derive.json'],'cat-file','blob')
    assert a['snapshot']==x['snapshot'] and a['binding']['dispatch']=='unverified'
    sample=root/'sample'/l
    shutil.copytree(work,sample)
    append(sample,test,a['code'])
    actual=terminal(suite(l,'baseline',sample,test))
    assert actual==value
    append(work,test,checked(a,actual))
    assert (work/test).read_bytes()==full
    events=[]
    for i,(_,_,n) in enumerate(a['cases']):
        if i and l=='java':events+=[x['entry']['marker']]*3
        events+=['SITE_IN_'+str(i)]+[x['entry']['marker']]*n+['SITE_OUT_'+str(i)]
    support=['observe.py','runner.sh','trace.mjs','controls.py','measure.py','common.py']
    adapter=hashlib.sha256(b''.join((kit/s).read_bytes() for s in support)).hexdigest()
    rule=dict(plan=sha(d/'derive.out'),op=op,pack=x['pack'],snapshot=x['snapshot'],adapter=adapter,
              events=events,files={k:sha(work/k) for k in [op,test]})
    tests=[test,'reference.txt','derive.json','worker.json']
    if l=='js':
        tests+=['boundary/']
        args=['v3','example.com','URL']
        reply=str(uuid.uuid3(uuid.NAMESPACE_URL,'example.com'))+'\n'
        rule['cross']=[args,args,reply,reply]
    build,cmd=commands(l,test)
    doc=dict(step='trial',spec='trial',branch='main',base=base,language=lang,
        scope=sorted((set(x['scope'])|set(x['tests']))-{test}),test_paths=tests,
        focus={op:[name]},test=cmd,build=build,env={'PYTHONPATH':'/trial/tools/py'} if l=='py' else {},
        run=read(root/'slices/frozen'/l/'spec.json')['options'],max_token_growth=40,
        outputs=dict(verdict=v,evidence=e,ledger=ledger),
        criteria=[dict(id='state',command=['python3','-B','/kit/observe.py'])],
        observation_v1=dict(report='unused.json',reference='reference.txt',select_run=True,worker=rule,invocation=True))
    pin=dict(doc=doc,tree=tree)
    policy=hashlib.sha256(json.dumps(pin,sort_keys=True).encode()).hexdigest()
    doc['observation_v1']['reviewed']=policy
    save(d/'review.json',pin)
    print(l,base,policy,len(tree),len(doc['scope']),len(events))
if __name__=='__main__':review()
