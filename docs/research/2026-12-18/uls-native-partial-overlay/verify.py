"""Read-time checks for one private partial trial, with three altered controls."""
import copy
import json
from pathlib import Path

ROOT = Path('/home/mc/.cache/lesscode/uls-native-partial-overlay-318')
STATE = next((ROOT / 'sessions/py/.git/lesscode/observations').glob('*'))
expected = json.loads((STATE / 'expected.json').read_text())
verdict = json.loads((STATE / 'results' / expected['run'] / 'verdict.json').read_text())
runs = {side: json.loads((ROOT / 'jobs/py/partial' / f'{side}-run.json').read_text())
        for side in ('base', 'step')}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify(partial, runs):
    require(expected['status'] == verdict['result'] == 'refused', 'refusal status')
    require(partial['schema'] == 'uls-shared-v2' and partial['language'] == 'python', 'schema/language')
    require(partial['run'] == expected['run'] == verdict['run'], 'attempt ID')
    require(partial['status'] == 'partial' and len(partial['open']) == 10, 'partial obligations')
    require(set(partial['sides']) == {'base', 'step'}, 'side names')
    for side in ('base', 'step'):
        receipt = runs[side]
        entry = partial['sides'][side]
        require(receipt['receipt'] == 'deconvolution-run-v1' and receipt['language'] == 'python', 'run receipt')
        require(entry['source'] == receipt['source_files_sha256'], 'source digest: ' + side)
        require(entry['test'] == receipt['test_files_sha256'], 'test digest: ' + side)
        require(entry['calls'] is None and entry['references'] == [], 'unobserved calls: ' + side)
    require({x['kind'] for x in partial['open']} >= {'calls-unavailable', 'loaded-artifacts-missing',
            'ordered-effects-missing', 'mutation-incomplete', 'failed-public-test',
            'protected-repair-missing'}, 'missing obligation')


original = verdict['partial']
verify(original, runs)
results = {}
for name in ('changed-run-source', 'mixed-attempt', 'false-complete'):
    altered = copy.deepcopy(original)
    target_runs = copy.deepcopy(runs)
    if name == 'changed-run-source':
        target_runs['step']['source_files_sha256']['more_itertools/more.py'] = '0' * 64
    elif name == 'mixed-attempt':
        altered['run'] = '0' * 64
    else:
        altered['status'] = 'complete'
        altered['open'] = []
    try:
        verify(altered, target_runs)
    except ValueError as exc:
        results[name] = 'refused: ' + str(exc)
    else:
        raise AssertionError('accepted ' + name)
verify(original, runs)
(Path(__file__).with_name('decisions.json')).write_text(json.dumps(results, indent=2) + '\n')
print(json.dumps({'partial': 'verified', 'open': len(original['open']),
                  'controls_refused': len(results), 'restored': 'verified'}))
