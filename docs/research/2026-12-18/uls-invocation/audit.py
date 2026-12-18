from common import *
import datetime,collections,uuid
def digest(b):return hashlib.sha256(b).hexdigest()
os.environ['W']=str(root)
from python_fix import verify as verify_initial
verify_initial(logs/'py-initial')
pins=read(root/'review.json')
times=[]
sizes=[0,0,0,0]
tags=set()
def audit(l):
    d=logs/l
    prior=root/'prior/logs'/l
    seal=root/'sealed/logs'/l
    rows=list(map(json.loads,(d/'calls').read_text().splitlines()))
    seconds=sum(r[2]-r[1] for r in rows)/1e9
    start=min(r[1] for r in rows)
    end=max(r[2] for r in rows)
    assert len(rows)<=80 and seconds<=900 and end-start<2100e9
    times.extend([start,end])
    rc={r[0]:r[3] for r in rows}
    assert len(rc)==len(rows)
    def output(k):return (d/(k+'.out')).read_bytes()+(d/(k+'.err')).read_bytes()
    for name in ['raw','start','derive']:
        assert not rc[name] and (d/(name+'.out')).read_bytes()==(seal/(name+'.out')).read_bytes()
    x=read(d/'start.out')
    a=read(d/'derive.out')
    frozen=read(seal/'frozen')
    doc=read(d/'declaration')
    pin=pins[doc['language']]
    reviewed=read(prior/'declaration')
    reviewed['base']=None
    reviewed['observation_v1']['invocation']=True
    reviewed['observation_v1']['worker']['adapter']=doc['observation_v1']['worker']['adapter']
    assert dict(doc,base=None)==pin['doc']==reviewed
    rule=doc['observation_v1']['worker']
    op,test=rule['op'],doc['test_paths'][0]
    assert rule['plan']==sha(d/'derive.out')==frozen['plan']
    assert rule['snapshot']==x['snapshot']==a['snapshot']
    repo=root/'audit'/l
    repo.parent.mkdir(exist_ok=True)
    subprocess.run(['git','clone','-qb','main',d/'history.bundle',repo],check=True)
    def g(*args):return subprocess.check_output(['git',*args],cwd=repo)
    def blob(rev,k):return g('show',rev+':'+k)
    tree=g('ls-tree','-r',doc['base']).decode().splitlines()
    assert {row.split('\t')[1]:row.split('\t')[0].split()[2] for row in tree}==pin['tree']
    assert blob(doc['base'],test)==(root/'ready'/l/test).read_bytes()+(seal/'check').read_bytes()
    assert blob(doc['base'],'derive.json')==(d/'derive.out').read_bytes()
    assert blob(doc['base'],'reference.txt')==(frozen['value']+'\n').encode()
    assert set(doc['scope'])==(set(x['tests'])|set(x['scope']))-{test}
    original=blob(doc['base'],op)
    assert rc['fault']==1 and read(d/'fault.verdict.json')['result']=='refused'
    change=read(root/'oracle'/l/'change')
    fault=original.replace(*(t.encode() for t in change))
    if l=='py':
        initial=read(logs/'py-initial/fault.expected.json')
        assert initial['run']!=read(d/'fault.expected.json')['run'] and rc['initial-fault']==2
        assert read(logs/'py-initial/declaration')['observation_v1']['worker']['adapter']!=rule['adapter']
    refused=read(d/'fault.expected.json')
    proof=refused['handoff']
    assert blob(refused['candidate'],op)==fault!=original
    assert proof==read(d/'fault.verdict.json')['fault']
    assert proof['candidate']==refused['candidate'] and proof['run']==refused['run']
    assert proof['source']==digest(fault) and proof['expected']==frozen['value']+'\n'
    assert proof['actual']!=frozen['value'] and proof['receipt']==sha(d/'fault.step-run.json')
    assert refused['status']=='refused' and refused['plan_sha256']==proof['plan']==rule['plan']
    def invocations(key,side,selection):
        rev=doc['base'] if side=='base' else selection['candidate']
        path=d/(key+'.'+side+'-run.json')
        r=read(path)
        cfg=read(d/(key+'.'+side+'-config.json'))
        assert cfg['env']['ULS_RUN']==selection['run'] and cfg['env']['ULS_SIDE']==side
        assert r['pack_sha256']==x['pack'] and r['source_files_sha256'][op]==digest(blob(rev,op))
        worker,=r['workers']
        calls=worker['collection']
        bad=key=='fault' and side=='step'
        assert [c['phase'] for c in calls]==(['open','open'] if bad else ['open','close'])
        for i,c in enumerate(calls):
            tag=selection['run']+'-'+side+'-'+c['phase']+'-'+str(i)
            assert c['id']==tag and tag not in tags and c['pid']>0
            tags.add(tag)
            assert c['ok'] and (c['exit']!=0)==bad and c['events']==rule['events']
            assert c['plan']==rule['plan'] and c['files']=={k:digest(blob(rev,k)) for k in [op,test]}
            assert c['actual']==c['plain']==(proof['actual'] if bad else frozen['value'])
            assert all(len(h)==64 for h in c['loaded'].values()) and c['loaded']
            if l in ['js','py']:assert c['observed']==c['loaded']
            if l=='js':
                cross=c['cross']
                assert cross['tag']==tag and cross['parent']==c['pid']
                loads=cross['loads']
                assert all(disk==loaded and trial==tag for _,disk,loaded,_,trial,_ in loads)
                assert len({p for *_,p in loads})==1
                for f,h in cross['inputs'].items():assert digest(blob(rev,'boundary/'+f))==h
                expected=list(rule['cross'])
                if side=='step' and key in ('launcher','pair'):
                    expected[1]=['v3','!example.com','URL']
                    if key=='launcher':expected[3]=str(uuid.uuid3(uuid.NAMESPACE_URL,'!example.com'))+'\n'
                assert cross['observed']==expected
                assert [v[3] for v in loads[:2]]==expected[:2]
        if not bad:
            assert worker['closing_baseline_passed'] and worker['worker']==1
            assert collections.Counter(m['class'] for m in r['mutants'])==r['counts_by_class']
            assert all(m['worker']==1 and m['reused_from'] is None and m['operator'] and len(m['sha256'])==64
                       and m['site']['file'] in doc['scope'] for m in r['mutants'])
        return r
    for side in ['base','step']:invocations('fault',side,refused)
    def verify(key):
        v=read(d/(key+'.verdict.json'))
        s=read(d/(key+'.expected.json'))
        e=read(d/(key+'.evidence.json'))
        assert s['candidate']==v['revision']==e['revision'] and s['plan_sha256']==rule['plan']==v['collection_plan']
        assert s['run']==v['run']==e['run'] and v['hashes']==e['hashes']
        assert sha(d/(key+'.evidence.json'))==v['observation_sha256']
        for f,oid in v['hashes']['scope'].items():
            assert g('rev-parse',s['candidate']+':'+f).decode().strip()==oid
        obs=e['criteria'][0]['observation']
        assert obs['receipt']=='invocation-v3' and obs['run']==s['run'] and obs['plan']==rule['plan']
        assert obs['repair']==proof==v['repair']
        sides=[]
        for side in ['base','step']:
            r=invocations(key,side,s)
            assert obs[side]['sha256']==sha(d/(key+'.'+side+'-run.json'))
            assert obs[side]['counts']==r['counts_by_class']
            for rep,raw in zip(obs[side]['calls'],r['workers'][0]['collection'],strict=True):
                assert dict(rep,seconds=None)==dict(raw,seconds=None)
                assert all(abs(t-u)<1e-8 for t,u in zip(rep['seconds'],raw['seconds'],strict=True))
            assert obs[side]['complete']==(l!='java')
            sides.append(r)
        return s,v,sides
    s,v,sides=verify('repair')
    assert all(blob(rev,op)==original for rev in [s['candidate'],doc['base']])
    if l!='js':assert s['prior_refusal']==refused['run']
    def both(key):
        for action in ('record','guard'):
            tag=key+'-'+action
            assert rc[tag]==1 and b'not a step' not in output(tag)
    if l=='java':
        assert rc['repair']==2 and s['status']=='incomplete' and v['result']=='not_judged'
        assert v['reasons']==['required mutation unresolved']
        assert all(r['counts_by_class']=={'timeout':2,'killed':10,'survived':2} for r in sides)
        timeouts=[[m['sha256'] for m in r['mutants'] if m['class']=='timeout'] for r in sides]
        assert timeouts[0]==timeouts[1]
        print('java timeouts',timeouts[0])
        both('open')
        assert not g('ls-tree','HEAD',doc['outputs']['ledger'])
        head='HEAD'
    else:
        assert all(set(r['counts_by_class'])<={'killed','survived'} for r in sides)
        assert s['status']=='observed' and v['result']=='accepted' and rc['repair']==rc['record']==rc['guard']==0
        assert s['verdict_sha256']==sha(d/'repair.verdict.json')
        for key in ['missing','mixed','stale']:both(key)
        assert b'missing committed evidence' in output('missing-guard')
        assert b'changed after the verdict' in output('stale-guard')
        head='HEAD^'
        assert len(blob(head,doc['outputs']['ledger']).splitlines())==1
    assert g('rev-parse',head+'^').decode().strip()==s['candidate']
    for k in ['verdict','evidence']:assert blob(head,doc['outputs'][k])==(d/('repair.'+k+'.json')).read_bytes()
    if l=='js':
        first,_,_=verify('first')
        assert first['candidate']==s['candidate'] and first['run']!=s['run'] and rc['first']==0
        assert first['prior_refusal']==s['prior_refusal']==read(d/'pair.expected.json')['run']!=proof['run']
        for key in ['launcher','pair']:
            choice,rejected,samples=verify(key)
            assert rc[key]==1 and rejected['reasons']==['crossing changed']
            print(key,samples[1]['workers'][0]['collection'][1]['cross']['observed'])
        for key,text in [('declaration','unreviewed declaration'),('plan','changed worker plan'),
                         ('wrong','no state counterexample'),('absent','missing counterexample'),('competing','block')]:
            assert rc[key]==3 and text.encode() in output(key)
        selected=read(d/'competing.expected.json')
        assert selected['run']==first['run'] and selected['status']=='incomplete'
        intervals={row[0]:row[1:3] for row in rows}
        assert intervals['first'][0]<intervals['competing'][0]<intervals['competing'][1]<intervals['first'][1]
        for key in ['events','interference']:
            assert rc[key]==2 and b'invocation mismatch' in output(key)
            for ev in read(d/(key+'.step-run.json'))['workers'][0]['collection']:
                if key=='events':assert ev['events']==[]
                else:assert ev['actual']=='changed'+ev['plain']
        for key in ['earlier','clone','no-fault','revoked']:both(key)
        assert b'differs from the selected' in output('earlier-guard')
        assert b'missing counterexample' in output('no-fault-guard')
        assert b'did not complete' in output('revoked-guard')
        assert rc['dirty']==3 and read(d/'dirty.expected.json')['status']=='incomplete'
    if l=='ts':
        assert rc['loaded']==2
        w=read(d/'loaded.step-run.json')['workers'][0]
        assert all(not e['ok'] and 'Queue.js' in e['error'] for e in w['collection']) and w['collection']
    costs=[sum(e['seconds'][i] for r in sides for e in r['workers'][0]['collection']) for i in range(3)]
    before=after=0
    for side,r in zip(['base','step'],sides):
        path='repair.'+side+'-run.json'
        oldrun=read(prior/path)
        index=lambda data:sorted((m['operator'],m['sha256'],m['class']) for m in data['mutants'])
        assert index(oldrun)==index(r),(l,side,index(oldrun),index(r))
        before+=(prior/path).stat().st_size
        after+=(d/path).stat().st_size
    data=[(where/'repair.evidence.json').stat().st_size for where in (prior,d)]+[before,after]
    for i,n in enumerate(data):sizes[i]+=n
    print(l,len(rows),round(seconds,3),v['result'],sides[1]['counts_by_class'],data,[round(t,3) for t in costs])
    return len(rows)
print('logged commands',sum(audit(l) for l in ['js','java','ts','py','rs']))
print('unique invocations checked',len(tags),'bytes',sizes)
print(*(datetime.datetime.fromtimestamp(t/1e9,datetime.timezone.utc).isoformat() for t in (min(times),max(times))))
