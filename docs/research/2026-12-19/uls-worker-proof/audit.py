"""Independent offline check. The argument is an extracted evidence directory."""
import hashlib,json,sys
from collections import Counter
from pathlib import Path as P
from validators import junit,origin,mocha,loaded
assert __debug__
root=P(sys.argv[1])
def read(f):return json.loads(f.read_bytes())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
answers=read(P(__file__).parent.parent/'uls-original-scope/audit.json')
def worker(key,path,proof,allowed):
    assert proof['worker']==path.name
    if proof['compile_exit']!=0:
        assert 'test_exit' not in proof
        return 'compile'
    raw=proof['test_exit']
    text=(path/'test.out').read_text()
    if key=='java':
        entries=(path/'classes').read_text()
        names,errors=junit(raw,text,52,proof['test']==allowed[1])
        assert len(proof['classes'])==2
        for c,h in proof['classes'].items():
            assert len(h)==64 and origin(entries,c,P(proof['dir']))==proof['origins'][c]
    else:
        expected=['Queue '+n for n in ('Gives the right size','Enqueues','Peeks',
            'For each gives the right ordering','For each can be interrupted','Contains previously added items')]
        if proof['test']==allowed[1]:expected.append(' sentinel removal')
        _,names,errors=mocha(raw,text,expected)
        assert len(proof['mappings'])==18
        for file,(src,emit,mapping) in proof['mappings'].items():
            assert sha(path/(P(file).stem+'.js.map'))==mapping
        loads=[json.loads(line) for line in (path/'loads').read_text().splitlines()]
        loaded(loads,proof['artifacts'])
        if 'loaded' in proof:assert loads[:5]==proof['loaded']
    assert proof['test'] in allowed
    if 'tests' not in proof:
        assert path.parent.name=='ts1' and errors==[' sentinel removal'] and raw==1
        return 'refused-title'
    assert proof['tests']==names and proof['failures']==errors
    return str(raw)
def audit(path):
    tag=path.name
    r=read(path/'result.json')
    k=r['key']
    assert r['end']-r['start']<4500
    assert r['engine']=='b2af20ae892bce9064d6f5547ad0ff3609f3a5800bb93543dc323d018a96011f'
    for f,h in r['scripts'].items():
        assert sha(root/('frozen'+r['iteration'])/f)==h
    cmd={}
    for name,rc,elapsed,out,err in r['commands']:
        assert 0<=elapsed<900
        assert out==sha(path/(name+'.out')) and err==sha(path/(name+'.err'))
        cmd[name]=rc
    prior=read(root/'prior'/(k+'2')/'result.json')
    assert all(r[x]==prior[x] for x in ('route','roles','inventory_sha','config','arms','mutation'))
    assert all(r['tools'][n]==h for n,h in prior['tools'].items() if n.startswith('/'))
    assert r['route']['sources']==answers[k]['sources']==sorted(read(path/'measure.out')['files'])
    plan=read(path/'unchanged.plan')
    assert r['route']==plan['before']==plan['after']
    assert all(cmd[n] for n in ('omission','manifest-stale','ambiguous','changed-plan','unclear-plan','reduced-plan','tamper-check'))
    allowed=(plan['original_test'],plan['contract']['regression_sha256'])
    counts=Counter()
    logs={}
    for d in (root/'worker-log'/tag).iterdir():
        proof=read(d/'proof.json')
        counts[worker(k,d,proof,allowed)]+=1
        logs[d.name]=proof
    states={}
    for name,(row,proof) in r['workers'].items():
        assert logs[row['worker']]==proof and row['exit']==int(proof['test_exit']!=0)
        states[name]=row['states']
    s=dict(status=r['phase'],seconds=round(r['end']-r['start'],2),commands=len(cmd),raw_exits=dict(counts),workers=len(logs),states=states)
    s['last']=r['commands'][-1][0]
    if r['phase']!='passed':
        assert 'stop' in r
        return s
    assert cmd['caught']==cmd['selected-test']==1 and cmd['restored']==0
    assert cmd['missed']==cmd['equivalent-test']==cmd['other']==cmd['upstream']==0
    assert states['restored']==states['equivalent-test']==states['upstream']==plan['contract']['states']
    assert states['missed']==states['caught']!=states['upstream']
    assert all(cmd[n+'-record']==1 for n in ('refused','missing','reorder','artifact'))
    assert cmd['publish-record']==cmd['repeat-record']==cmd['commit-guard']==cmd['replay']==0
    s['ordinary']={}
    for stage in ['unchanged','equivalent','fault','repair']:
        d=read(path/(stage+'.check'))
        assert d['invocation']['status']==('partial' if stage=='fault' else 'complete')
        if stage=='fault':
            assert d['first']==0 and d['observations']['step']['calls'][0]['states']==states['missed']
            refusal=d['run']
        else:
            assert d['open']==[]
            s['ordinary'][stage]={side:json.loads(d['ordinary'][side+'-run.json'])['counts_by_class'] for side in ['base','step']}
        for side in ('base','step'):
            arm=d['observations'][side]
            assert len(arm['calls'])==3
            cap=json.loads(arm['artifact'])
            assert cap['mutants'][0]['class']=='killed'
            for call in arm['calls']:
                p=logs[call['worker']]
                assert p['source']==call['loaded'][1] and p['test']==call['test'][1]
                assert call['exit']==int(p['test_exit']!=0)
    assert list(d['controls'])==[refusal]
    replay=json.loads((path/'replay.out').read_text().splitlines()[-1])
    assert replay['new']!=replay['original']==d['run'] and replay['witnesses']!=[refusal]
    s['replay']=replay
    return s
print(json.dumps({d.name:audit(d) for d in sorted((root/'evaluations').iterdir()) if (d/'result.json').is_file()},indent=2,sort_keys=True))
