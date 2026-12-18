"""Frozen R365 ordinary reader controls inside the restored reviewed kit."""
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path('/home/mc/.cache/lesscode/uls-compact-partial-container-316')
REPO = ROOT / 'repo'
EP = REPO / '.kiro/specs/trial/evidence.json'
VP = REPO / '.kiro/specs/trial/verdict.json'
SP = next((REPO / '.git/lesscode/observations').glob('*/expected.json'))
LEDGER = REPO / '.kiro/ledger.jsonl'
CANDIDATE = Path(__file__).parents[1] / 'uls-python-fail-prefix/evidence/candidate.json'
BASE = {p: p.read_bytes() for p in (EP, VP, SP)}
BINARY = '/home/mc/.cache/lesscode/uls-compact-receipt-283-evidence/core'
IMAGE = 'sha256:93ce27a88655056a51dbdd8f5f2d7ddc071c7b0070fb288a37b5a285fc83971e'


def canon(obj):
    return (json.dumps(obj, indent=2) + '\n').encode()


def run():
    args = ['docker', 'run', '--rm', '--network', 'none', '--cpus', '2',
            '--memory', '2g', '-u', '1000:1000', '-e', 'HOME=/trial',
            '-v', str(ROOT) + ':/trial', '-v', str(ROOT / 'kit') + ':/kit:ro',
            '-v', BINARY + ':/trial/tools/core:ro', '-w', '/trial', IMAGE,
            '/trial/tools/core', 'step', 'record', '--repo', '/trial/repo',
            '--declaration', '.kiro/specs/trial/step.json']
    p = subprocess.run(args, capture_output=True, text=True, timeout=30)
    return {'exit': p.returncode, 'stdout': p.stdout, 'stderr': p.stderr,
            'ledger_written': LEDGER.exists()}


def install(kind):
    e, v, s = (json.loads(BASE[p]) for p in (EP, VP, SP))
    obs = e['criteria'][0]['observation']
    if kind == 'consistent-partial':
        obs['step']['complete'] = False
        obs['shared']['status'] = 'partial'
        obs['shared']['open'] = [{'side': 'step', 'kind': 'mutation-incomplete'}]
    elif kind == 'original-python-candidate':
        obs['shared'] = json.loads(CANDIDATE.read_text())
    else:
        raise ValueError(kind)
    eb = canon(e)
    v['observation_sha256'] = hashlib.sha256(eb).hexdigest()
    vb = canon(v)
    s['verdict_sha256'] = hashlib.sha256(vb).hexdigest()
    EP.write_bytes(eb)
    VP.write_bytes(vb)
    SP.write_bytes(canon(s))


def restore():
    for path, data in BASE.items():
        path.write_bytes(data)
    LEDGER.unlink(missing_ok=True)


results = {}
for kind in ('consistent-partial', 'original-python-candidate'):
    restore()
    install(kind)
    result = run()
    results[kind] = result
    assert result['exit'] != 0 and not result['ledger_written'], (kind, result)
restore()
result = run()
results['restored'] = result
assert result['exit'] == 0 and result['ledger_written'], result
(Path(__file__).with_name('decisions.json')).write_text(json.dumps(results, indent=2) + '\n')
print(json.dumps(results, indent=2))
