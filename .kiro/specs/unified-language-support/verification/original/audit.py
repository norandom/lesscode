"""Audit an installed run using source checksums, raw commands and committed receipts."""
import hashlib
import json
from pathlib import Path
import sys

assert __debug__
trial = Path(sys.argv[1])
phase = sys.argv[2]
assert phase in ('scope', 'binding', 'history')
research = Path(__file__).resolve().parents[5] / 'docs/research/2026-12-19'
def read(path):
    return json.loads(path.read_bytes())
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
expected = read(research/'uls-original-scope/audit.json')
sys.path.insert(0,str(research/'uls-java-prediction'))
from matrix import review

def audit(key):
    folder = trial/phase/'evaluations'/key
    r = read(folder/'result.json')
    assert r['phase'] == 'passed' and r['iteration'] == phase and r['key'] == key
    assert r['engine'] == sha(trial/'final/bin/lesscode-core')
    assert r['end']-r['start'] < 4500
    codes = {}
    for name,code,elapsed,out,err in r['commands']:
        assert 0 <= elapsed < 900 and name not in codes
        assert out == sha(folder/(name+'.out')) and err == sha(folder/(name+'.err'))
        codes[name] = code
    plan = read(folder/'unchanged.plan')
    route = r['route']
    assert read(folder/'discover.out')['route'] == route == plan['before'] == plan['after']
    assert plan['review']['sources'] == sorted(read(folder/'measure.out')['files']) == route['sources']
    for field in ('sources','tests','declaration'):
        assert route[field] == expected[key][field]
    assert plan['engine'] == r['engine']
    assert all(codes[n] > 0 for n in ('omission','manifest-stale','ambiguous','changed-plan',
                                      'unclear-plan','reduced-plan','tamper-check'))
    if key=='ts':
        assert codes['barrel'] and codes['conflict']
    if key=='java':
        assert read(folder/'reverse.out')['route']==route
    if key=='rs':
        assert codes['feature']
    result = dict(files=r['files'], inventory=r['inventory_sha'], route=route,
                  build_inputs=plan['review']['build_inputs'], tool_hashes=r['tools'],
                  steps=codes, seconds=round(r['end']-r['start'],3))
    if phase!='scope':
        assert route['entry']==plan['contract']['entry'] and codes['foreign-entry-plan']>0
        assert codes['entry-record']==codes['provider-record']==1
        for name,(row,proof) in r['workers'].items():
            identities=[row['loaded'][1],row['test'][1]]
            if key=='py':
                assert proof['test'][:3]==[plan['contract']['call_line'],*identities]
            elif key=='js':
                assert proof['artifacts']==identities and proof['loaded'][0][:2]==identities
            elif key=='rs':
                assert len(proof['binary'])==len(proof['library'])==64
                if name in ('selected-test','caught'):
                    assert row['exit']==1 and proof['run']=='error: test run failed'
                else:
                    assert row['exit']==0 and 'Summary' in proof['run'] and 'passed' in proof['run']
            else:
                assert row['worker'] == proof['worker']
                assert proof==read(trial/'worker-log'/phase/key/row['worker']/'proof.json')
                assert identities==[proof['source'],proof['test']]
            assert row['entry'] == plan['contract']['entry'] and row['provider'] == plan['contract']['provider']
        result['workers'] = r['workers']
        assert all(codes[n]==1 for n in ('missing-record','reorder-record','artifact-record','refused-record'))
        assert read(folder/'fault.check')['first']==0
    if phase=='history':
        result['publication'] = review(folder)
        result['ordinary'] = {}
        for stage in ('unchanged','equivalent','repair'):
            data=read(folder/(stage+'.check'))
            assert data['invocation']['status']=='complete' and not data['open']
            result['ordinary'][stage]={k:json.loads(data['ordinary'][k+'-run.json'])['counts_by_class']
                                       for k in ('base','step')}
    return result

print(json.dumps(dict(engine=sha(trial/'final/bin/lesscode-core'),
                      projects={key:audit(key) for key in ('py','js','ts','java','rs')}),
                 sort_keys=True, indent=2))
