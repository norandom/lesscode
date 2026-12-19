"""Read the extracted evidence only, without invoking Git, a compiler or project code."""
import hashlib,json,sys
from pathlib import Path as P
assert __debug__
root=P(sys.argv[1])
def read(path):return json.loads(path.read_bytes())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
here=P(__file__).parent
answers=read(here.parent/'uls-original-scope/audit.json')
versions={'js1':1,'py1':2,'java1':2,'ts1':2,'rs1':3,'js2':4,'py2':4,'java2':4,'ts2':5,'rs2':6}
summary={}
engines=set()
for tag,v in versions.items():
    path=root/'evaluations'/tag
    r=read(path/'result.json')
    k=r['key']
    assert k+r['iteration']==tag and r['end']-r['start']<4500
    for name,h in r['scripts'].items():
        assert sha(root/f'frozen{v}'/name)==h
    engines.add(r['engine'])
    cmds={}
    for name,rc,duration,out,err in r['commands']:
        assert duration<900 and name not in cmds
        assert sha(path/(name+'.out'))==out and sha(path/(name+'.err'))==err
        cmds[name]=rc
    s=summary[tag]={'candidate':v,'seconds':round(r['end']-r['start'],2),'phase':r['phase'],'last':list(cmds)[-1],
        'commands':len(cmds),'last_exit':rc,'files':r['files'],'inventory_sha':r['inventory_sha']}
    if tag.endswith('1'):
        assert 'stop' in r
        continue
    a=answers[k]
    assert s['inventory_sha']==summary[k+'1']['inventory_sha']
    inv=read(path/'inventory.out')
    assert all(inv['files'][p]['sha256']==h for p,(h,_) in r['roles'].items())
    assert r['route']==read(path/'discover.out')['route']
    assert r['route']['sources']==a['sources']==sorted(read(path/'measure.out')['files'])
    assert r['route']['tests']==a['tests']
    plan=read(path/'unchanged.plan')
    assert plan['before']==plan['after']==r['route']
    assert plan['review']['sources']==a['sources'] and plan['engine']==r['engine']
    assert plan['test']==plan['original_test']==r['roles'][plan['contract']['test']][0]
    for name in ['omission','manifest-stale','ambiguous','changed-plan','unclear-plan','reduced-plan','tamper-check']:
        assert cmds[name]>0
    assert 'competing constructors' in (path/'unclear-plan.err').read_text()
    assert read(path/'tamper.check')['invocation']['status']=='partial'
    if k=='ts':assert cmds['conflict'] and cmds['barrel']
    if k=='java':assert read(path/'reverse.out')['route']==r['route']
    if k=='rs':assert cmds['feature']
    s.update(sources=len(a['sources']),tests=len(a['tests']),declaration=r['route']['declaration'],
             helpers={row[3]:row[1] for row in r['route']['helpers'] if row[3] in
                'seek consume Node remove isAtFullCapacity BoundedCollection LinkedList first removeElementAtIndex len set_len CapacityError capacity'.split()})
    if 'workers' in r:
        workers=r['workers']
        s['states']={name:row[0]['states'] for name,row in workers.items()}
        good,bad=s['states']['upstream'],s['states']['missed']
        assert good==plan['contract']['states']==s['states']['equivalent-test']
        assert good[1]==bad[1] and good[0]!=bad[0] and good[-1]!=bad[-1]
        assert good[-1]!=s['states']['other'][-1]
        assert cmds['upstream']==cmds['missed']==cmds['equivalent-test']==0
    if r['phase']!='passed':
        assert 'stop' in r
        continue
    assert all(cmds[stage+'-record']==1 for stage in ['artifact','missing','reorder','refused'])
    assert cmds['publish-record']==cmds['repeat-record']==cmds['commit-guard']==cmds['replay']==0
    assert cmds['caught']==cmds['selected-test']==1 and cmds['restored']==0
    for stage in ['unchanged','equivalent','fault','repair']:
        doc=read(path/(stage+'.check'))
        assert doc['invocation']['status']==('partial' if stage=='fault' else 'complete')
        if stage=='fault':
            assert doc['first']==0 and doc['observations']['step']['calls'][0]['states']==bad
            refusal=doc['run']
        else:
            assert doc['open']==[]
            for side in ['base','step']:
                arm=doc['observations'][side]
                cap=json.loads(arm['artifact'])
                assert len(arm['calls'])==3 and cap['mutants'][0]['class']=='killed'
                assert arm['calls'][0]['states']==arm['calls'][2]['states']==good
    assert list(doc['controls'])==[refusal]
    fresh=json.loads((path/'replay.out').read_text().splitlines()[-1])
    assert fresh['original']==doc['run'] and fresh['new']!=doc['run'] and fresh['witnesses']!=[refusal]
    assert (path/'replay/repair-guard.log').is_file()
    s.update(replay=fresh,ordinary_counts={side:json.loads(doc['ordinary'][side+'-run.json'])['counts_by_class'] for side in ['base','step']})
assert len(engines)==1
print(json.dumps(dict(engine=engines.pop(),rows=summary),sort_keys=True,indent=2))
