"""Offline cross-checks against Java evaluation one and the original JUnit population."""
import json, sys
from pathlib import Path
assert __debug__
root = Path(sys.argv[1])
def read(p):
    return json.loads(p.read_bytes())
first = read(root / 'prior/java1/result.json')
assert first['phase'] == 'R.2'
def state(size):
    return [size, 'NullPointerException', size]
assert first['workers']['missed'][0]['states'] == state(5)
original = set(first['workers']['upstream'][1]['tests'])
assert len(original) == 52 and 'testRemoveError1' in original
def verify(d):
    result = read(d / 'result.json')
    if d.name == 'java2':
        assert result['phase']=='R.3' and 'bundle' in result['stop']
        assert result['tools']==dict(first['tools'], **{
            'probe.py':'39e26f5e06d194445574d611f5aa67e51f339db6cb2bf137a419404f7c9f0d9a'})
    else:
        assert result['tools']==first['tools']
    for key in ('engine', 'arms', 'inventory_sha', 'config', 'roles', 'route', 'mutation'):
        assert first[key] == result[key], key
    assert result['end'] <= 1797716814  # 2026-12-19 22:46:54 CET
    selected = result['selected']
    assert selected['sha256'] == first['selected']['sha256']
    assert selected['site']['start_line'] == 246
    assert selected['operator'] == 'drop_statement'
    proof = {}
    for path in (root / 'worker-log' / d.name).glob('*/proof.json'):
        p = read(path)
        if p['compile_exit'] == 0:
            assert set(p['tests']) - {'testSentinel'} == original
            assert p['test_exit'] == int(bool(p['failures']))
            proof[p['worker']] = p
    if result['phase'] != 'passed':
        assert 'stop' in result
        print(d.name, 'stopped', result['phase'])
        return
    workers = result['workers']
    for name, size in [('upstream',1),('other',0),('missed',5),('caught',5),('restored',1)]:
        row, report = workers[name]
        assert row['states'] == state(size)
        assert report['failures'] == (['testSentinel'] if name == 'caught' else [])
    assert 'testRemoveError1' in workers['selected-test'][1]['failures']
    fresh = d / 'replay/fresh'
    summary = json.loads((d / 'replay.out').read_text().splitlines()[-1])
    before, after = read(d / 'repair.check'), read(fresh / 'evidence')
    assert summary['new'] == after['run'] != before['run']
    assert list(after['controls']) == summary['witnesses'] and len(after['controls']) == 1
    assert set(before['controls']).isdisjoint(after['controls'])
    assert len((fresh / 'ledger').read_text().splitlines()) == 1
    def ids(doc):
        assert doc['invocation']['status'] == 'complete' and not doc['open']
        seen = set()
        for arm in doc['observations'].values():
            assert len(arm['calls']) == 3 and arm['calls'][0]['states'] == state(1)
            for call in arm['calls']:
                record = proof[call['worker']]
                assert record['test'] == call['test'][1] and record['source'] == call['loaded'][1]
                seen.add(call['worker'])
        assert len(seen) == 6
        return seen
    assert ids(before).isdisjoint(ids(after))
    print(d.name, 'verified original tests, mutation, faulty state, regression and replay')
for folder in sorted((root / 'evaluations').glob('java*')):
    verify(folder)
