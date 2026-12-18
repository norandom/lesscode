"""Read-time match of inspectable partial evidence and retained run receipts."""

from pathlib import Path
import json

w = Path('/home/mc/.cache/lesscode/uls-public-partial-324')
repo = w / 'sessions/py'
doc = json.loads((repo / '.kiro/specs/trial/evidence.json').read_text())
verdicts = []
for path in (repo / '.git/lesscode/observations').rglob('verdict.json'):
    value = json.loads(path.read_text())
    if 'partial' in value:
        verdicts.append(value)
assert len(verdicts) == 1
verdict = verdicts[0]
assert verdict['result'] == 'refused'
assert doc['receipt'] == 'step-partial-evidence-v1'
assert doc['status'] == doc['shared']['status'] == 'partial'
assert doc['run'] == doc['shared']['run'] == verdict['run']
assert doc['shared'] == verdict['partial']
assert len(doc['shared']['open']) == 10
for side in ('base', 'step'):
    run = json.loads((w / f'jobs/py/partial/{side}-run.json').read_text())
    assert doc['shared']['sides'][side]['source'] == run['source_files_sha256']
    assert doc['shared']['sides'][side]['test'] == run['test_files_sha256']
    assert doc['shared']['sides'][side]['calls'] is None
    assert doc['shared']['sides'][side]['references'] == []
out = {'run': doc['run'], 'status': doc['status'],
       'open': len(doc['shared']['open']), 'sides': list(doc['shared']['sides']),
       'private_public_equal': True, 'run_receipts_equal': True}
Path('docs/research/2026-12-18/uls-public-partial-overlay/verification.json').write_text(
    json.dumps(out, indent=2) + '\n')
print(out)
