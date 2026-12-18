from common import *
from variants import fix
from collections import Counter
import copy,datetime,re
roots=read(Path('/kit/roots.json'))
current=read(root/'runlogs/current.json')
tags=set()
sizes=[0,0,0,0]
times=[]
def digest(b):return hashlib.sha256(b).hexdigest()
def audit(l):
    d=logs/l
    prior=root/'prev/logs'/l
    rows=list(map(json.loads,(d/'calls').read_text().splitlines()))
    seconds={k:(end-start)/1e9 for k,start,end,*_ in rows}
    statuses={r[0]:r[3] for r in rows}
    lo,hi=min(r[1] for r in rows),max(r[2] for r in rows)
    times.extend([lo,hi])
    assert len(rows)==len(seconds)<=60 and sum(seconds.values())<=900 and hi-lo<=2100e9
    assert all('ULS_REPAIR_OF' not in r[-1] for r in rows)
    assert 'fatal: not a tree object' in (root/'runlogs'/(l+'-review.log')).read_text()
    for key in ['start','derive']:
        assert not statuses[key] and (d/(key+'.out')).read_bytes()==(prior/(key+'.out')).read_bytes()
    assert statuses['baseline']==0
    pin=read(d/'review.json')
    doc=pin['doc']
    assert pin==current[doc['language']]
    saved=copy.deepcopy(pin)
    policy=saved['doc']['observation_v1'].pop('reviewed')
    assert policy==digest(json.dumps(saved,sort_keys=True).encode())
    assert saved['doc']==read(prior/'declaration')
    base=roots[l]
    assert doc['base']==base
    rule=doc['observation_v1']['worker']
    op,test=rule['op'],doc['test_paths'][0]
    assert rule['plan']==sha(d/'derive.out') and read(d/'derive.out')['binding']['dispatch']=='unverified'
    repo=root/'audit'/l
    repo.parent.mkdir(exist_ok=True)
    subprocess.run(['git','clone','-qb','main',d/'history.bundle',repo],check=True)
    def g(*args):return subprocess.check_output(['git',*args],cwd=repo)
    def blob(rev,k):return g('show',rev+':'+k)
    def rev(name):return g('rev-parse',name).decode().strip()
    def tree(name):return {r.split('\t')[1]:r.split('\t')[0].split()[2] for r in g('ls-tree','-r',name).decode().splitlines()}
    assert int(g('rev-list','--count','--all'))<=20
    assert pin['tree']==tree(base) and len(pin['tree'])<=512
    initial=read(d/'initial')
    head=initial['head']
    decl='.kiro/specs/trial/step.json'
    assert not initial['local'] and initial['base']==rev(head+'~~~')==base and initial['parent']==rev(head+'^')
    assert set(initial['files'])==set(pin['tree'])|{decl} and json.loads(blob(head,decl))==doc
    assert g('bundle','list-heads',d/'input.bundle').decode().split()==[head,'refs/heads/main']
    assert g('diff','--name-only',head+'^',head).decode().splitlines()==[op]
    original=blob(base,op)
    assert blob(head,op)==fix(l,original)!=original
    assert blob(head+'^',op)!=blob(head,op)
    assert blob(base,'derive.json')==(d/'derive.out').read_bytes()
    value=blob(base,'reference.txt').decode().rstrip('\n')
    assert value in (d/'baseline.out').read_text()+(d/'baseline.err').read_text()
    def out(key):return (d/(key+'.out')).read_bytes()+(d/(key+'.err')).read_bytes()
    for key,msg in [('unreplayed','exactly one local'),('omit','unreviewed declaration'),('policy','inactive policy'),
                    ('weaker','unreviewed declaration'),('extra','extra input')]:
        assert statuses[key]==3 and msg.encode() in out(key)
    assert json.loads(blob('origin/omit',decl))['test_paths']==[f for f in doc['test_paths'] if f!='worker.json']
    assert json.loads(blob('origin/policy',decl))['observation_v1']['reviewed']=='0'*64
    assert json.loads(blob('origin/weaker',decl))['max_token_growth']==doc['max_token_growth']+1
    assert 'extra.txt' in tree('origin/extra')
    if l in ['js','java','ts']:
        old=logs/(l+'-initial')
        assert statuses['initial-fault']==2 and read(old/'fault.expected.json')['status']=='incomplete'
        assert not (old/'fault.step-run.json').exists()
        for i in [1,2]:assert "assert l=='py'" in (old/f'fault.base-run.first-run-w1-{i}.log').read_text()
    def verify(key,proof):
        verdict=read(d/(key+'.verdict.json'))
        state=read(d/(key+'.expected.json'))
        fault=key in ('fault','other')
        candidate=state['candidate']
        assert state['run']==verdict['run'] and candidate==verdict['revision'] and verdict['base']==base
        assert state['plan_sha256']==rule['plan']
        if fault:
            proof=state['handoff']
            assert statuses[key]==1 and state['status']=='refused' and proof==verdict['fault']
            assert proof['candidate']==candidate and proof['run']==state['run'] and proof['plan']==rule['plan']
            assert proof['source']==digest(blob(candidate,op))==read(prior/'fault.expected.json')['handoff']['source']
            assert proof['run']!=read(prior/'fault.expected.json')['run']
            assert proof['actual']==read(prior/'fault.expected.json')['handoff']['actual']!=value
            assert proof['receipt']==sha(d/(key+'.step-run.json'))
        else:
            assert rev(candidate+'^')==proof['candidate'] and verdict['repair']==proof
            evidence=d/(key+'.evidence.json')
            assert verdict['observation_sha256']==sha(evidence)
            obs=read(evidence)['criteria'][0]['observation']
            assert obs['repair']==proof and obs['policy']==policy and obs['run']==state['run']
            assert obs['plan']==rule['plan'] and blob(candidate,op)==fix(l,original)
        for side in ['base','step']:
            path=d/(key+'.'+side+'-run.json')
            run=read(path)
            source=base if side=='base' else candidate
            worker,=run['workers']
            assert run['source_files_sha256'][op]==digest(blob(source,op)) and run['pack_sha256']==rule['pack']
            bad=fault and side=='step'
            assert [c['phase'] for c in worker['collection']]==(['open','open'] if bad else ['open','close'])
            for n,c in enumerate(worker['collection']):
                tag=state['run']+'-'+side+'-'+c['phase']+'-'+str(n)
                assert c['id']==tag and tag not in tags and c['pid']>0
                tags.add(tag)
                assert c['ok'] and (c['exit']!=0)==bad and c['events']==rule['events']
                assert c['files']=={k:digest(blob(source,k)) for k in [op,test]} and c['plan']==rule['plan']
                assert c['actual']==c['plain']==(proof['actual'] if bad else value)
                assert c['loaded'] and all(len(h)==64 for h in c['loaded'].values())
                if l in ['js','py']:assert c['observed']==c['loaded']
                if l=='js':
                    cross=c['cross']
                    assert cross['tag']==tag and cross['parent']==c['pid']
                    expect=copy.deepcopy(rule['cross'])
                    if key in ['other','pair'] and side=='step':expect[1][1]='!example.com'
                    assert cross['observed']==expect and [v[3] for v in cross['loads'][:2]]==expect[:2]
                    assert all(a==b and t==tag for _,a,b,_,t,_ in cross['loads'])
            if not fault:
                assert obs[side]['sha256']==sha(path) and obs[side]['counts']==run['counts_by_class']
                assert worker['closing_baseline_passed'] and Counter(m['class'] for m in run['mutants'])==run['counts_by_class']
                assert all(m['operator'] and len(m['sha256'])==64 and m['reused_from'] is None for m in run['mutants'])
                for a,b in zip(obs[side]['calls'],worker['collection'],strict=True):assert dict(a,seconds=None)==dict(b,seconds=None)
        return proof
    proof=verify('fault',None)
    assert proof['candidate']==initial['parent']
    verify('repair',proof)
    if l=='js':
        assert statuses['ambiguous']==3 and b'exactly one local' in out('ambiguous')
        other=verify('other',None)
        verify('pair',other)
        assert statuses['pair']==1 and read(d/'pair.verdict.json')['reasons']==['crossing changed']
        assert read(d/'repair.expected.json')['prior_refusal']==read(d/'pair.expected.json')['run']!=proof['run']
    if l=='py':assert statuses['old-record']==126 and b'Permission denied' in out('old-record')
    for verb in ['record','guard']:
        key=('old-resume-' if l=='py' else 'old-')+verb
        assert statuses[key]==3 and b'unknown field' in out(key) and b'reviewed' in out(key)
    if l=='java':
        assert statuses['repair']==2 and read(d/'repair.verdict.json')['reasons']==['required mutation unresolved']
        for side in ['base','step']:
            timeouts=[m for m in read(d/f'repair.{side}-run.json')['mutants'] if m['class']=='timeout']
            assert {m['site']['start_line'] for m in timeouts}=={248,249} and len(timeouts)==2
    ok=statuses['repair']==0
    verdict=read(d/'repair.verdict.json')
    assert verdict['revision']==head and rev('HEAD^^' if ok else 'HEAD^')==head
    pub='HEAD^' if ok else 'HEAD'
    for k in ['verdict','evidence']:assert blob(pub,doc['outputs'][k])==(d/('repair.'+k+'.json')).read_bytes()
    if ok:
        assert verdict['result']=='accepted' and statuses['record']==statuses['guard']==0
        assert json.loads(blob(pub,doc['outputs']['ledger']))['verdict_sha256']==sha(d/'repair.verdict.json')
        for k in ['stale','fresh']:
            for verb in ['record','guard']:assert statuses[k+'-'+verb]==1
    else:
        assert statuses['open-record']==statuses['open-guard']==1 and not g('ls-tree','HEAD',doc['outputs']['ledger'])
    cost=[]
    for where in [prior,d]:
        cost+=[(where/'repair.evidence.json').stat().st_size,sum((where/f'repair.{s}-run.json').stat().st_size for s in ['base','step'])]
    for i,c in enumerate(cost):sizes[i]+=c
    plans=[]
    for side in ['base','step']:
        cfg=read(d/f'repair.{side}-config.json')
        assert cfg['env']['ULS_RUN']==read(d/'repair.expected.json')['run'] and cfg['env']['ULS_SIDE']==side
        assert cfg['env']['ULS_ADAPTER']==rule['adapter']
        assert set(doc['focus'][op])<=set(cfg['functions'][op])
        plans.append(cfg['functions'])
    assert plans[0]==plans[1]
    index=lambda w:{(m['operator'],m['sha256'],m['class']) for m in read(w/'repair.base-run.json')['mutants']}
    print(l,'selected',sorted(f for names in plans[0].values() for f in names),
          'previous base triples missing',len(index(prior)-index(d)))
    print(l,len(pin['tree']),len(rows),round(sum(seconds.values()),3),[round(seconds[k],3) for k in ['fault','repair']],
          verdict['result'],verdict['reasons'],cost)
    for s in ['base','step']:
        r=read(d/f'repair.{s}-run.json')
        print(s,r['counts_by_class'],[m['sha256'][:12] for m in r['mutants'] if m['class']=='timeout'])
    return len(rows)
print('commands',sum(audit(l) for l in ['py','js','ts','java','rs']))
print(len(tags),'tagged calls',sizes)
print(*(datetime.datetime.fromtimestamp(t/1e9,datetime.timezone.utc).isoformat() for t in (min(times),max(times))))
