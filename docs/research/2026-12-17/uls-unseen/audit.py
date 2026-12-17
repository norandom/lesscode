from compare import *
import uuid,datetime
def digest(b):return hashlib.sha256(b).hexdigest()
def output(l,key):
    return b''.join((logs/l/(key+'.'+ext)).read_bytes() for ext in ['out','err'])
counts={}
times=[]
for l,(lang,name) in specs.items():
    d=logs/l
    rows=list(map(json.loads,(d/'calls').read_text().splitlines()))
    seconds=sum(r[2]-r[1] for r in rows)/1e9
    times.extend([rows[0][1],rows[-1][2]])
    rc={r[0]:r[3] for r in rows}
    counts[l]=rc
    assert len(rows)==len(rc)<=65 and seconds<=540 and rows[-1][2]-rows[0][1]<=1500e9
    assert all(0<=r[2]-r[1]<=(180 if r[0].endswith('check') else 60)*1e9 for r in rows)
    raw=read(d/'raw.out')
    x=read(d/'start.out')
    assert raw['files']==manifest(root/'fresh'/l) and x['files']==manifest(root/'ready'/l)
    assert raw['status']==dict(ts='ambiguous',java='no direct test').get(l,'candidate')
    assert not raw['complete'] and not x['complete'] and raw['query']==x['query']==name
    op,test=choose(l,x)
    assert rc['stale']==3 and b'stale input' in output(l,'stale')
    assert read(d/'moved.out')['leads']==['relocated'+Path(test).suffix]
    for key,status in [('absent','no direct test'),('compete','ambiguous')]:
        z=read(d/(key+'.out'))
        assert z['status']==status and z['entry'] is None
    assert read(d/'restored.out')==x and read(d/'eligible')==x['snapshot']
    for key in ['base','equal','fault','repair']:
        y=read(d/(key+'-selection.out'))
        assert choose(l,y)==(op,test)
        src=(root/'ready'/l/op).read_bytes()
        if key=='equal':src+=b'\n'
        if key=='fault':src=src.replace(*(v.encode() for v in read(oracle(l)/'change')))
        t=(root/'ready'/l/test).read_bytes()+(oracle(l)/'extra').read_bytes()
        assert y['files']=={**x['files'],op:digest(src)}
        entry=y['entry']
        i=entry['offset']
        edited=src[:i]+entry['insert'].encode()+src[i:]
        assert digest(edited)==entry['after']
        assert read(d/(key+'.pair'))==[digest(src),digest(t),digest(edited),digest(t),entry['marker']]
        for label in ['suite','reached','client','observed']:
            k=key+'-'+label
            if (l,k)==('py','base-suite'):
                assert rc[k]==1 and b'No module named pytest' in output(l,k)
                k='fixed-suite'
            client=label in ['client','observed']
            code=(100 if l=='rs' else 1) if client and key=='fault' else 0
            assert rc[k]==code
            if l in ('ts','java'):assert rc[k+'-build']==0
            payload=output(l,k)
            assert (entry['marker'].encode() in payload)==(label in ['reached','observed'])
            if client:assert ('STATE='+truth[l][key=='fault']).encode() in payload
    doc=read(d/'declaration')
    assert doc['focus']=={op:[name]} and set(doc['scope'])==(set(x['scope'])|set(x['tests']))-{test}
    assert doc['test_paths']==[test,'reference.txt']
    clone=root/'audit'/l
    clone.parent.mkdir(exist_ok=True)
    subprocess.run(['git','clone','-qb','main',d/'history.bundle',clone],check=True)
    def git(*args):return subprocess.check_output(['git',*args],cwd=clone)
    assert git('show',doc['base']+':'+op)==(root/'ready'/l/op).read_bytes()
    assert git('show','HEAD:'+test)==t
    print(l,raw['status'],'effects',len(x['effects']),'calls',len(rc),'seconds',round(seconds,3))
    print(' native',[(k,v) for k,v in rc.items() if k.endswith(('check','guard','record'))])
    assert rc['badcheck']==1 and b'tests do not pass' in output(l,'badcheck')
    logs1=list((d/'first-run').glob('*.log'))
    assert logs1 and any(('STATE='+truth[l][1]).encode() in p.read_bytes() for p in logs1)
    for key in ['badcheck','goodcheck']:
        v=read(d/(key+'.verdict.json'))
        s=read(d/(key+'.expected.json'))
        assert s['candidate']==v['revision'] and s['run']==v['run']
        assert v['result']==('refused' if rc[key] else 'accepted')
        for f,oid in v['hashes']['scope'].items():
            assert oid==git('rev-parse',v['revision']+':'+f).decode().strip()
        assert set(v['hashes']['scope'])==set(doc['scope'])
        for side in ['base','step']:
            r=read(d/(key+'.'+side+'-run.json'))
            assert r['pack_sha256']==x['pack']
            rev=v['base'] if side=='base' else v['revision']
            assert r['source_files_sha256'][op]==digest(git('show',rev+':'+op))
            assert all(m['operator'] and len(m['sha256'])==64 and m['site']['file'] in doc['scope'] for m in r['mutants'])
            if key=='goodcheck':print(' ',side,r['sites'],len(r['sites_without_operator']),r['counts_by_class'])
    if rc['goodcheck']:
        assert 'record' not in rc
        continue
    e=d/'goodcheck.evidence.json'
    assert s['prior_refusal']==read(d/'badcheck.expected.json')['run']
    assert read(e)['provisional']
    assert sha(e)==v['observation_sha256'] and sha(d/'goodcheck.verdict.json')==s['verdict_sha256']
    assert read(e)['run']==v['run'] and s['status']=='observed'
    obs=read(e)['criteria'][0]['observation']
    assert obs['actual']==obs['expected']==truth[l][0]+'\n'
    assert git('show','HEAD^:'+doc['outputs']['evidence'])==e.read_bytes()
    assert len(git('show','HEAD^:'+doc['outputs']['ledger']).splitlines())==1
    assert git('show','HEAD^:'+op)==(root/'ready'/l/op).read_bytes()
    assert git('rev-parse','HEAD^^').decode().strip()==s['candidate']
    for cmd in ['record','guard']:
        assert rc[cmd]==0 and rc['stale-'+cmd]==1 and b'changed after the verdict' in output(l,'stale-'+cmd)
assert read(logs/'js/boundary.out')['status']=='absent'
assert counts['ts']['boundary']==3 and b'index.ts:1:7' in output('ts','boundary')
for key in ['base','altered','pair','repair']:
    dst=logs/'cross'/key
    src,ts,launch,handler=read(dst/'paths')
    files=read(dst/'files')
    assert all(sha(dst/Path(p).name)==files[p] for p in (src,ts,handler))
    assert files[src]==files[launch]
    if key=='repair':assert files==read(logs/'cross/base/files')
    def uid(name):return (str(uuid.uuid3(uuid.NAMESPACE_URL,name))+'\n').encode()
    assert b'pass 19' in output('ts',key+'-cross-suite')
    assert output('ts',key+'-cross-direct')==uid('example.com')
    for i,ns in enumerate(['URL',' URL '] if key=='base' else ['URL']):
        rows=list(map(json.loads,(dst/str(i)).read_text().splitlines()))
        assert all(files[k]==d==b for k,d,b,a in rows)
        assert [r[0] for r in rows[:2]]==[launch,handler]
        assert rows[0][3]==['v3','example.com',ns]
        assert rows[1][3]==['v3','!example.com' if key in ['altered','pair'] else 'example.com',ns]
        for tag in ['plain','traced']:
            label=key+'-cross-'+tag+str(i)
            assert counts['js'][label]==i
            if i:assert b'TypeError: Invalid UUID' in output('js',label)
            else:assert output('js',label)==uid('!example.com' if key=='altered' else 'example.com')
assert b'ERR_MODULE_NOT_FOUND' in output('js','base-cross-missing')
print('crossing matched, commands',sum(map(len,counts.values())))
print(*(datetime.datetime.fromtimestamp(t/1e9,datetime.timezone.utc).isoformat() for t in (min(times),max(times))))
