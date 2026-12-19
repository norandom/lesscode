"""Retrospective checks of the three H-ULS-364 receipts, without executing a project."""
import json,sys
from pathlib import Path
assert __debug__
root=Path(sys.argv[1])/'evaluations'
def read(p):return json.loads(p.read_bytes())
def result(k):return read(root/k/'result.json')
j,t,u=map(result,['java1','ts1','ts2'])
assert [r['phase'] for r in (j,t,u)]==['R.2','R.3','passed']
for key,n in [('upstream',1),('other',0),('missed',5)]:
    call,proof=j['workers'][key]
    assert call['states']==[n,'NullPointerException',n]
    assert len(proof['tests'])==52 and not proof['failures']
assert all(r['workers']['selected-test'][1]['test_exit']==3 for r in (t,u))
assert u['workers']['caught'][1]['failures']==[' sentinel removal']
p=root/'ts2'
assert 'observable difference at state 0' in read(p/'fault.verdict')['reasons']
lines=(p/'replay.out').read_text().splitlines()
assert lines[:-1]==['unselected guard 1','partial plan 0','partial check 2',
    'partial record 1','partial guard 1','fault0 plan 0','fault0 check 1',
    'repair plan 0','repair check 0','repair record 0','repair guard 0']
summary=json.loads(lines[-1])
a=read(p/'repair.check')
b=read(p/'replay/fresh/evidence')
assert a['run']==summary['original'] and b['run']==summary['new']
assert list(b['controls'])==summary['witnesses'] and len(b['controls'])==1
assert set(a['controls']).isdisjoint(b['controls'])
assert b['open']==[] and b['invocation']['status']=='complete'
assert len((p/'replay/fresh/ledger').read_text().splitlines())==1
def workers(record):
    ids=set()
    for arm in record['observations'].values():
        assert len(arm['calls'])==3 and arm['calls'][0]['states']==[['uls',0],'Error',0]
        for c in arm['calls']:
            proof=read(root.parent/'worker-log/ts2'/c['worker']/'proof.json')
            assert [proof['source'],proof['test']]==[c['loaded'][1],c['test'][1]]
            ids.add(c['worker'])
    assert len(ids)==6
    return ids
assert workers(a).isdisjoint(workers(b))
print('3 evaluations, Java counterexample, TypeScript refusals and fresh workers verified')
