"""One offline matrix from extracted R430, R431 and amended Java receipts."""
import json, sys
from pathlib import Path
assert __debug__
def read(p):
    return json.loads(p.read_bytes())
def review(folder):
    result = read(folder / 'result.json')
    assert result['phase'] == 'passed'
    route = result['route']
    codes = {name: code for name, code, *_ in result['commands']}
    for name in ('upstream', 'missed', 'equivalent-test', 'restored', 'unchanged-check',
                 'equivalent-check', 'repair-check', 'publish-record', 'repeat-record',
                 'commit-guard', 'replay'):
        assert codes[name] == 0, name
    for name in ('caught','selected-test','fault-check','artifact-record','missing-record',
                 'reorder-record','refused-record'):
        assert codes[name] == 1, name
    for name in ('ambiguous', 'manifest-stale','omission','unclear-plan','reduced-plan',
                 'changed-plan','tamper-check'):
        assert codes[name] > 0, name
    states = {name: row['states'] for name,(row,_) in result['workers'].items()}
    assert states['upstream'] == states['restored'] == states['equivalent-test']
    assert states['missed'] == states['caught']
    for alternative in ('other', 'missed'):
        assert states[alternative][1] == states['upstream'][1]
        assert states[alternative][-1] != states['upstream'][-1]
    fault = read(folder / 'fault.check')
    assert fault['first'] == 0 and fault['invocation']['status'] == 'partial'
    assert fault['observations']['step']['calls'][0]['states'] == states['missed']
    repair = read(folder / 'repair.check')
    assert list(repair['controls']) == [fault['run']]
    fresh = read(folder / 'replay/fresh/evidence')
    replay = json.loads((folder / 'replay.out').read_text().splitlines()[-1])
    assert fresh['run'] == replay['new'] != repair['run'] == replay['original']
    assert list(fresh['controls']) == replay['witnesses'] and len(fresh['controls']) == 1
    assert fault['run'] not in fresh['controls']
    assert len((folder / 'replay/fresh/ledger').read_text().splitlines()) == 1
    def workers(d):
        assert d['invocation']['status'] == 'complete' and d['open'] == []
        return {c['worker'] for arm in d['observations'].values() for c in arm['calls']}
    assert workers(repair).isdisjoint(workers(fresh))
    assert len(workers(repair)) == len(workers(fresh)) == 6
    assert sorted(read(folder / 'measure.out')['files']) == route['sources']
    return dict(engine=result['engine'], files=result['files'], sources=len(route['sources']),
                tests=len(route['tests']), receiver=route['owner'], declaration=route['declaration'],
                original=states['upstream'], fault=states['missed'], alternate=states['other'],
                repair=repair['run'], replay=fresh['run'])
if __name__ == '__main__':
    a,b,c = (Path(arg)/'evaluations' for arg in sys.argv[1:])
    paths = [a/'py2', a/'js2', b/'ts2', a/'rs2']
    paths.extend(p for p in c.glob('java*') if read(p/'result.json')['phase']=='passed')
    rows = {p.name: review(p) for p in paths}
    assert len(rows) == 5 and len({r['engine'] for r in rows.values()}) == 1
    print(json.dumps(rows, indent=2, sort_keys=True))
