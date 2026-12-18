from measure import *
from compare import truth
import datetime,uuid
def digest(b):return hashlib.sha256(b).hexdigest()
def output(l,k):return b''.join((logs/l/(k+'.'+ext)).read_bytes() for ext in ['out','err'])
def value(l,k):
    v,=re.findall(rb'^AMP>(.*?)<END\r?$',output(l,k),re.M)
    return v.decode()
def git(repo,*args):
    return subprocess.check_output(['git',*args],cwd=repo)
def native(l,d,state,op,test,src,protected,fault):
    clone=root/'audit'/l
    clone.parent.mkdir(exist_ok=True)
    subprocess.run(['git','clone','-qb','main',d/'history.bundle',clone],check=True)
    g=lambda *args:git(clone,*args)
    doc=read(d/'declaration')
    assert set(doc['scope'])==(set(x['scope'])|set(x['tests']))-{test}
    assert doc['focus']=={op:[specs[l][1]]} and doc['test_paths']==[test,'reference.txt']
    assert read(d/'eligible')==sha(d/'check')
    assert g('show',doc['base']+':'+op)==src
    assert g('show',doc['base']+':reference.txt')==(state+'\n').encode()
    assert g('show',doc['base']+':'+test)==(root/'ready'/l/test).read_bytes()
    assert g('show','HEAD:'+test)==protected
    assert g('show','HEAD:'+op)==src+b'\n'
    assert any(re.search(rb'^AMP>(.*?)<END\r?$',p.read_bytes(),re.M) and
        b'AMP>'+value(l,'fault').encode()+b'<END' in p.read_bytes() for p in (d/'first-run').glob('*.log'))
    for key,source in [('badcheck',fault),('goodcheck',src)]:
        v=read(d/(key+'.verdict.json'))
        s=read(d/(key+'.expected.json'))
        assert s['candidate']==v['revision'] and s['run']==v['run']
        assert rc[key]==int(key=='badcheck')
        assert v['result']==('refused' if rc[key] else 'accepted')
        assert g('show',v['revision']+':'+op)==source and g('show',v['revision']+':'+test)==protected
        for path,oid in v['hashes']['scope'].items():
            assert oid==g('rev-parse',v['revision']+':'+path).decode().strip()
        assert set(v['hashes']['scope'])==set(doc['scope'])
        for side in ['base','step']:
            r=read(d/(key+'.'+side+'-run.json'))
            assert r['pack_sha256']==x['pack']
            assert r['source_files_sha256'][op]==digest(src if side=='base' else source)
            assert all(m['operator'] and len(m['sha256'])==64 and m['site']['file'] in doc['scope'] for m in r['mutants'])
            if key=='goodcheck':print(' ',side,r['sites'],len(r['sites_without_operator']),r['counts_by_class'])
    assert s['prior_refusal']==read(d/'badcheck.expected.json')['run']
    assert s['status']=='observed' and sha(d/'goodcheck.verdict.json')==s['verdict_sha256']
    e=d/'goodcheck.evidence.json'
    assert read(e)['provisional'] and read(e)['run']==v['run'] and sha(e)==v['observation_sha256']
    obs=read(e)['criteria'][0]['observation']
    assert obs['actual']==obs['expected']==state+'\n'
    assert g('show','HEAD^:'+doc['outputs']['evidence'])==e.read_bytes()
    assert g('rev-parse','HEAD^^').decode().strip()==s['candidate']
    assert len(g('show','HEAD^:'+doc['outputs']['ledger']).splitlines())==1
    for cmd in ['record','guard']:
        assert rc[cmd]==0 and rc['stale-'+cmd]==1 and b'changed after the verdict' in output(l,'stale-'+cmd)
times=[]
calls={}
for l in specs:
    d=logs/l
    rows=list(map(json.loads,(d/'calls').read_text().splitlines()))
    seconds=sum(r[2]-r[1] for r in rows)/1e9
    times.extend([rows[0][1],rows[-1][2]])
    rc={r[0]:r[3] for r in rows}
    calls[l]=rc
    assert len(rows)==len(rc)<=65 and seconds<=540 and rows[-1][2]-rows[0][1]<=1500e9
    assert all(0<=r[2]-r[1]<=(180 if r[0].endswith('check') else 60)*1e9 for r in rows)
    assert all(rc[k]==0 for k in rc if k.endswith('-build'))
    raw=read(d/'raw.out')
    x=read(d/'start.out')
    op,test=pair(x)
    w=root/'ready'/l
    assert [op,test]==read(oracle(l)/'answer') and x['files']==manifest(w)
    assert raw.get('gap')==dict(java='no direct test',ts='ambiguous',rs='observer collision').get(l)
    assert not raw['complete']
    a=read(d/'derive.out')
    assert a['snapshot']==x['snapshot'] and not a['complete']
    assert rc['stale']==3 and b'stale input' in output(l,'stale')
    assert read(d/'missing.out')['gap']=='no direct test' and read(d/'duplicate.out')['gap']=='ambiguous'
    src=(w/op).read_bytes()
    original=(w/test).read_bytes()
    fault=src.replace(*(v.encode() for v in read(oracle(l)/'change')))
    assert src!=fault
    print(l,raw.get('gap','proposed'),a.get('gap',a.get('read')),len(rc),round(seconds,3))
    failure=100 if l=='rs' else 1
    keys=['miss','original-client','fault-client']
    if l=='java':
        assert a['gap']=='no terminal read' and not (d/'check').exists() and 'badcheck' not in rc
        keys.append('repair-client')
        hits=[h for h in x['hits'] if h[0]==test]
        assert [h[1][0] for h in hits]==[26,27,28,35] and a['site']==[test,26]
        assert all(h[2].startswith('list.') for h in hits[:3]) and hits[3][2].startswith('queue.')
    else:
        f=read(d/'frozen')
        state=f['value']
        assert a==read(d/'restore.out') and read(d/'moved.out')['code']==a['code']
        assert read(d/'capture.out')['gap']=='observer collision'
        assert read(d/'range.out')['gap']=='no terminal read'
        assert a['read'] in original.decode().splitlines()[a['read_line']-1]
        assert f['source']==a['snapshot'] and f['check']==sha(d/'check') and f['plan']==sha(d/'derive.out')
        assert state==value(l,'one')==value(l,'two') and rc['one']==rc['two']==0
        assert checked(a,state).encode()==(d/'check').read_bytes()
        protected=original+(d/'check').read_bytes()
        assert len(a['cases'])<=8 and len((d/'check').read_bytes())<=32768
        keys+=['base','equal','fault','repair','rename']
    for k in keys:
        bad=k in ['fault','fault-client']
        assert rc[k]==(failure if bad else 0)
        code=fault if bad or k=='miss' else src+(b'\n' if k=='equal' else b'')
        if k.endswith('client'):
            client=original+(oracle(l)/'extra').read_bytes()
            assert ('STATE='+truth[l][int(bad)]).encode() in output(l,k)
        elif k=='miss':client=original
        else:
            assert (value(l,k)!=state)==bad
            client=protected
            if k=='rename':
                b=read(d/'renamed.out')
                assert b['receiver']=='sampleReceiver'
                client=(d/'renamed-test').read_bytes()+checked(b,state).encode()
        assert read(d/(k+'.files'))=={**x['files'],op:digest(code),test:digest(client)}
    if l!='java':
        print(' ',len(a['cases']),'variants',state,'->',value(l,'fault'))
        native(l,d,state,op,test,src,protected,fault)
assert read(logs/'js/boundary.out')['status']=='absent'
assert calls['ts']['boundary']==3 and b'index.ts:1:7' in output('ts','boundary')
def trace(folder,number='0'):
    rows=list(map(json.loads,(folder/number).read_text().splitlines()))
    files=read(folder/'files')
    assert all(files[k]==d==b for k,d,b,a in rows)
    return [(k,a) for k,d,b,a in rows]
base=logs/'cross/base'
reference=trace(base)
for key in ['base','altered','pair','repair']:
    dst=logs/'cross'/key
    src,ts,launch,handler=read(dst/'paths')
    files=read(dst/'files')
    assert all(sha(dst/Path(p).name)==files[p] for p in (src,ts,handler))
    assert files[src]==files[launch]
    if key=='repair':assert files==read(base/'files')
    assert b'pass 19' in output('ts',key+'-cross-suite')
    uid=lambda name:(str(uuid.uuid3(uuid.NAMESPACE_URL,name))+'\n').encode()
    assert output('ts',key+'-cross-direct')==uid('example.com')
    current=trace(dst)
    assert [k for k,a in current]==[k for k,a in reference]
    changes=[k for (k,a),(_,b) in zip(reference,current) if a!=b]
    assert bool(changes)==(key in ('altered','pair'))
    if changes:assert changes[0]==handler
    reply=output('js',key+'-cross-plain0')
    assert reply==output('js',key+'-cross-traced0')==uid('!example.com' if key=='altered' else 'example.com')
    print(key,'first changed request',changes[:1],'same reply',reply==output('js','base-cross-plain0'))
assert trace(base,'1')[1][1][-1]==' URL '
for k in ['plain1','traced1']:assert b'TypeError: Invalid UUID' in output('js','base-cross-'+k)
assert b'ERR_MODULE_NOT_FOUND' in output('js','base-cross-missing')
print(sum(map(len,calls.values())),'commands')
print(*(datetime.datetime.fromtimestamp(t/1e9,datetime.timezone.utc).isoformat() for t in (min(times),max(times))))
