from common import *
import re,datetime,uuid
from collections import Counter
def digest(b):return hashlib.sha256(b).hexdigest()
def audit(l):
    d=logs/l
    rows=list(map(json.loads,(d/'calls').read_text().splitlines()))
    seconds=sum(r[2]-r[1] for r in rows)/1e9
    assert len(rows)<=65 and seconds<=720 and rows[-1][2]-rows[0][1]<1800e9
    times.extend([rows[0][1],rows[-1][2]])
    rc={r[0]:r[3] for r in rows}
    assert len(rc)==len(rows)
    def output(k):return (d/(k+'.out')).read_bytes()+(d/(k+'.err')).read_bytes()
    old=root/'sealed/logs'/l
    for name in ['raw','start','derive']:
        assert not rc[name] and (d/(name+'.out')).read_bytes()==(old/(name+'.out')).read_bytes()
    x=read(d/'start.out')
    a=read(d/'derive.out')
    frozen=read(old/'frozen')
    doc=read(d/'declaration')
    rule=doc['observation_v1']['worker']
    op,test=rule['op'],doc['test_paths'][0]
    assert rule['plan']==sha(d/'derive.out')==frozen['plan']
    assert rule['snapshot']==x['snapshot']==a['snapshot']
    repo=root/'audit'/l
    repo.parent.mkdir(exist_ok=True)
    subprocess.run(['git','clone','-qb','main',d/'history.bundle',repo],check=True)
    def g(*args):return subprocess.check_output(['git',*args],cwd=repo)
    def blob(rev,k):return g('show',rev+':'+k)
    assert blob(doc['base'],test)==(root/'ready'/l/test).read_bytes()+(old/'check').read_bytes()
    assert blob(doc['base'],'derive.json')==(d/'derive.out').read_bytes()
    assert blob(doc['base'],'reference.txt')==(frozen['value']+'\n').encode()
    assert set(doc['scope'])==(set(x['tests'])|set(x['scope']))-{test}
    assert rc['fault']==1 and read(d/'fault.verdict.json')['result']=='refused'
    change=read(root/'oracle'/l/'change')
    original=blob(doc['base'],op)
    fault=original.replace(*(t.encode() for t in change))
    refused=read(d/'fault.expected.json')
    assert blob(refused['candidate'],op)==fault!=original
    assert refused['status']=='refused' and refused['plan_sha256']==rule['plan']
    assert any(value!=frozen['value'].encode() for file in d.glob('fault.step-run.first-run-*.log')
               for value in re.findall(rb'^AMP>(.*?)<END',file.read_bytes(),re.M))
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
        assert obs['receipt']=='worker-observation-v2' and obs['run']==s['run'] and obs['plan']==rule['plan']
        sides=[]
        for side in ['base','step']:
            path=d/(key+'.'+side+'-run.json')
            assert obs[side]['receipt'].encode()==path.read_bytes() and obs[side]['sha256']==sha(path)
            run=read(path)
            assert run['pack_sha256']==x['pack'] and run['void'] is None and not run['incomplete']
            worker,=run['workers']
            h=worker['collection']
            z=h['report']
            rev=doc['base'] if side=='base' else s['candidate']
            assert worker['closing_baseline_passed'] and worker['worker']==1
            cfg=read(d/(key+'.'+side+'-config.json'))
            assert cfg['env']['ULS_RUN']==s['run'] and cfg['env']['ULS_SIDE']==side
            assert h['run']==s['run'] and h['side']==side and h['adapter']==rule['adapter']
            assert h['ok'] and h['plain']==[z['actual']]==[frozen['value']]
            assert z['plan']==rule['plan'] and z['side']==side and z['run']==s['run']
            assert z['files']=={k:digest(blob(rev,k)) for k in (op,test)}==rule['files']
            assert z['observed'][op]==x['entry']['after'] and z['events']==rule['events']
            assert run['source_files_sha256'][op]==z['files'][op] and z['loaded']
            assert Counter(m['class'] for m in run['mutants'])==run['counts_by_class']
            assert all(m['worker']==1 and m['reused_from'] is None and m['operator'] and len(m['sha256'])==64
                       and m['site']['file'] in doc['scope'] for m in run['mutants'])
            if l=='js':
                cross=z['cross']
                assert all(disk==loaded for _,disk,loaded,_ in cross['loads'])
                for f,hsh in cross['inputs'].items():assert digest(blob(rev,'boundary/'+f))==hsh
                assert (cross['observed']!=rule['cross'])==(side=='step' and key in ('launcher','pair'))
            sides.append(run)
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
        wrong,_,_=verify('altered')
        first,_,_=verify('first')
        assert s['prior_refusal']==first['prior_refusal']==read(d/'pair.expected.json')['run']!=refused['run']
        assert wrong['prior_refusal']==refused['run']
        assert wrong['candidate']==first['candidate']==s['candidate']!=g('rev-parse','origin/altered').decode().strip()
        assert len({wrong['run'],first['run'],s['run']})==3 and rc['first']==rc['altered']==0
        for key in ['launcher','pair']:
            choice,rejected,samples=verify(key)
            assert rc[key]==1 and rejected['reasons']==['crossing changed']
            act=samples[1]['workers'][0]['collection']['report']['cross']['observed']
            assert act[0]==rule['cross'][0] and act[1]==['v3','!example.com','URL']
            assert act[2]==rule['cross'][2]
            name='example.com' if key=='pair' else '!example.com'
            assert act[3]==str(uuid.uuid3(uuid.NAMESPACE_URL,name))+'\n'
            print(key,act)
        for key in ['events','loaded','missing-tool','changed-plan']:
            assert rc[key]==(3 if key=='changed-plan' else 2)
            print(key,rc[key],output(key).decode()[:95].strip())
        assert read(d/'events.step-run.json')['workers'][0]['collection']['report']['events']==[]
        mismatch=read(d/'loaded.step-run.json')['workers'][0]['collection']
        assert not mismatch['ok'] and 'AssertionError' in mismatch['report']['error']
        assert b'/missing/runner' in output('missing-tool') and b'changed worker plan' in output('changed-plan')
        assert b'differs from the selected' in output('earlier-guard')
        assert b'missing selected' in output('clone-guard')
        assert b'did not complete' in output('revoked-guard')
        for key in ['earlier','clone','revoked']:both(key)
        assert rc['dirty']==3 and read(d/'dirty.expected.json')['status']=='incomplete'
    print(l,len(rows),round(seconds,3),v['result'],sides[1]['counts_by_class'])
    return len(rows)
times=[]
print('logged commands',sum(audit(l) for l in ['java','ts','py','rs','js']))
print(*(datetime.datetime.fromtimestamp(t/1e9,datetime.timezone.utc).isoformat() for t in (min(times),max(times))))
