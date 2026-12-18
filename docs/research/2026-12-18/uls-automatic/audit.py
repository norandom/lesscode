from common import *
from collections import Counter
import datetime,copy
tags=set()
times=[]
size=[0]*6
checks=0
def digest(b):return hashlib.sha256(b).hexdigest()
def audit(l):
    global checks
    d=logs/l
    prior=root/'prior/logs'/l
    doc=read(prior/'review.json')['doc']
    rule=doc['observation_v1']['worker']
    init=read(prior/'initial')
    base=doc['base']
    op,test=rule['op'],doc['test_paths'][0]
    decl='.kiro/specs/trial/step.json'
    private=root/'runlogs'/l/digest(decl.encode())
    rows=list(map(json.loads,(d/'calls').read_text().splitlines()))
    seconds={k:(end-start)/1e9 for k,start,end,*_ in rows}
    previous={k:(end-start)/1e9 for k,start,end,*_ in map(json.loads,(prior/'calls').read_text().splitlines())}
    rc={r[0]:r[3] for r in rows}
    low,high=min(r[1] for r in rows),max(r[2] for r in rows)
    times.extend([low,high])
    assert len(rows)==len(rc)<=40 and high-low<2100e9 and sum(seconds.values())<=900
    commands=[r for r in rows if r[5][1:3]==['step','check']]
    assert len(commands)==len(list(d.glob('*.checkout')))
    for key,_,_,_,where,args,env in commands:
        before,after,_,_=read(d/(key+'.checkout'))
        assert before==after and len(before['index'])==64 and before['branch']=='refs/heads/main'
        assert 'untouched' in before['files'] and not any(p in before['files'] for p in doc['outputs'].values())
        assert len(before['files'])<=512 and seconds[key]<480
        assert args==[tool,'step','check','--declaration',decl,'--work',str(root/'jobs'/l/key),'--workers','1']
        assert env=={}
        checks+=1
    assert read(d/'missing.checkout')[2]==0
    assert [r[0] for r in commands].count('repair')==1
    def output(k):return (d/(k+'.err')).read_bytes()+(d/(k+'.out')).read_bytes()
    for key in ['missing','ambiguous']:
        assert rc[key]==3 and key.encode() in output(key) and b'predecessor' in output(key)
        assert not (d/(key+'-parent.base-run.json')).exists()
    repo=root/'audit'/l
    repo.parent.mkdir(exist_ok=True)
    subprocess.run(['git','clone','-qb','main',d/'history.bundle',repo],check=True)
    def g(*args):return subprocess.check_output(['git',*args],cwd=repo)
    def blob(r,k):return g('show',r+':'+k)
    def rev(r):return g('rev-parse',r).decode().strip()
    assert int(g('rev-list','--count','--all'))<=20
    assert rev('origin/missing^')==rev(init['head']+'^^')
    assert len(g('show','-s','--format=%P','origin/ambiguous').split())==2
    assert json.loads(blob(init['head'],decl))==doc
    assert digest(blob(base,'derive.json'))==rule['plan']
    reference=blob(base,'reference.txt').decode()
    def invocation(key,side,selection,fault,pair):
        source=base if side=='base' else selection['candidate']
        name=key+'.'+side
        cfg=read(d/(name+'-config.json'))
        assert cfg['env']['ULS_RUN']==selection['run'] and cfg['env']['ULS_SIDE']==side
        assert cfg['env']['ULS_ADAPTER']==rule['adapter']
        run=read(d/(name+'-run.json'))
        worker,=run['workers']
        assert run['source_files_sha256'][op]==digest(blob(source,op)) and run['pack_sha256']==rule['pack']
        bad=fault and side=='step'
        calls=worker['collection']
        assert [c['phase'] for c in calls]==(['open','open'] if bad else ['open','close'])
        actual=selection['handoff']['actual'] if bad else reference.rstrip('\n')
        for n,c in enumerate(calls):
            tag=selection['run']+'-'+side+'-'+c['phase']+'-'+str(n)
            assert c['id']==tag and tag not in tags and c['pid']>0
            tags.add(tag)
            assert c['ok'] and (c['exit']!=0)==bad and c['events']==rule['events']
            assert c['files']=={k:digest(blob(source,k)) for k in [op,test]} and c['plan']==rule['plan']
            assert c['actual']==c['plain']==actual and c['loaded'] and all(len(h)==64 for h in c['loaded'].values())
            if l in ['js','py']:assert c['observed']==c['loaded']
            if l=='js':
                cross=c['cross']
                assert cross['tag']==tag and cross['parent']==c['pid']
                expect=copy.deepcopy(rule['cross'])
                if pair and side=='step':expect[1][1]='!example.com'
                assert cross['observed']==expect and [v[3] for v in cross['loads'][:2]]==expect[:2]
                assert all(a==b and t==tag for _,a,b,_,t,_ in cross['loads'])
                for f,h in cross['inputs'].items():assert digest(blob(source,'boundary/'+f))==h
        if not bad:
            assert worker['closing_baseline_passed']
            assert Counter(m['class'] for m in run['mutants'])==run['counts_by_class']
            assert all(m['operator'] and len(m['sha256'])==64 and m['reused_from'] is None for m in run['mutants'])
        if key in ['repair','repair-parent']:
            original=('fault' if fault else 'repair')+'.'+side
            index=lambda r:sorted((m['operator'],m['sha256'],m['class']) for m in r['mutants'])
            assert index(run)==index(read(prior/(original+'-run.json'))),(l,key,side,'mutation difference')
            assert cfg['functions']==read(prior/(original+'-config.json'))['functions']
        return run
    def verify(key):
        pair=key=='pair'
        old=key+'-parent'
        s=read(d/(key+'.expected.json'))
        f=read(d/(old+'.expected.json'))
        proof=f['handoff']
        assert s['candidate']==read(d/(key+'.checkout'))[0]['head']
        assert rev(s['candidate']+'^')==f['candidate']==proof['candidate']
        assert f['status']=='refused' and f==read(private/(f['run']+'.json'))
        assert proof==read(d/(old+'.verdict.json'))['fault']
        assert f['run']==proof['run']!=s['run'] and f['run']!=read(prior/'fault.expected.json')['run']
        assert proof['plan']==s['plan_sha256']==f['plan_sha256']==rule['plan']
        assert proof['receipt']==sha(d/(old+'.step-run.json'))
        assert proof['base']==base and proof['expected']==reference
        assert proof['actual']==read(prior/'fault.expected.json')['handoff']['actual']!=reference.rstrip('\n')
        assert proof['source']==digest(blob(f['candidate'],op)) and proof['events']==rule['events']
        assert blob(s['candidate'],op)!=blob(f['candidate'],op)
        if not pair:assert (s['candidate'],f['candidate'])==(init['head'],init['parent'])
        verdict=read(d/(key+'.verdict.json'))
        evidence=read(d/(key+'.evidence.json'))
        obs=evidence['criteria'][0]['observation']
        assert sha(d/(key+'.evidence.json'))==verdict['observation_sha256']
        assert s['run']==obs['run']==verdict['run']==evidence['run']
        assert s['candidate']==evidence['revision']==verdict['revision']
        assert obs['repair']==proof==verdict['repair'] and obs['policy']==doc['observation_v1']['reviewed']
        for side in ['base','step']:
            invocation(old,side,f,True,pair)
            run=invocation(key,side,s,False,pair)
            assert obs[side]['sha256']==sha(d/(key+'.'+side+'-run.json')) and obs[side]['counts']==run['counts_by_class']
            for a,b in zip(obs[side]['calls'],run['workers'][0]['collection'],strict=True):
                assert dict(a,seconds=None)==dict(b,seconds=None)
        return s,verdict
    s,v=verify('repair')
    assert s==read(private/'expected.json')
    if l=='js':
        assert rc['altered']==1 and b'changes tests' in output('altered') and rc['policy']==3
        assert rc['equivalent-parent']==3 and b'did not reproduce' in output('equivalent-parent')
        assert rc['pair']==1 and verify('pair')[1]['reasons']==['crossing changed']
        first,_=verify('first')
        assert first['status']=='observed' and first['run']!=s['run'] and first['candidate']==s['candidate']
        stop=read(d/'interrupt.expected.json')
        assert rc['interrupt']==-9 and stop['status']=='incomplete' and stop['run'] not in [s['run'],first['run']]
        assert 'stage-me' in read(d/'interrupt.checkout')[0]['files']
        assert (d/'interrupt-parent.step-run.json').exists() and (d/'interrupt.base-config.json').exists()
        assert rc['revoked-record']==rc['revoked-guard']==rc['mixed-record']==1
        assert b'private evidence changed' in output('mixed-record')
    if l=='java':
        assert rc['repair']==2 and v['reasons']==['required mutation unresolved'] and s['status']=='incomplete'
        assert rc['open-record']==rc['open-guard']==1
        assert rev('HEAD')==init['head'] and not g('ls-tree','HEAD',doc['outputs']['ledger'])
    else:
        assert rc['repair']==rc['record']==rc['guard']==0 and s['status']=='observed'
        assert rev('HEAD^^')==s['candidate'] and v['result']=='accepted'
        for name in ['verdict','evidence']:assert blob('HEAD^',doc['outputs'][name])==(d/('repair.'+name+'.json')).read_bytes()
        assert json.loads(blob('HEAD^',doc['outputs']['ledger']))['verdict_sha256']==sha(d/'repair.verdict.json')
        for k in ['stale','fresh']:
            for verb in ['record','guard']:assert rc[k+'-'+verb]==1
    raw=lambda folder,key:sum((folder/(key+'.'+side+'-run.json')).stat().st_size for side in ['base','step'])
    cost=[(prior/'repair.evidence.json').stat().st_size,raw(prior,'repair'),
          (d/'repair.evidence.json').stat().st_size,raw(d,'repair'),raw(d,'repair-parent'),
          sum(p.stat().st_size for p in private.rglob('*') if p.is_file())]
    for i,c in enumerate(cost):size[i]+=c
    print(l,len(rows),len(commands),round(sum(seconds.values()),3),round(previous['repair']+previous['fault'],3),
          round(seconds['repair'],3),v['result'],read(d/'repair.step-run.json')['counts_by_class'],cost)
    return len(rows)
print('commands',sum(audit(l) for l in ['py','js','ts','java','rs']))
print(checks,'checkout comparisons',len(tags),'tagged calls',size)
print(*(datetime.datetime.fromtimestamp(t/1e9,datetime.timezone.utc).isoformat() for t in (min(times),max(times))))
