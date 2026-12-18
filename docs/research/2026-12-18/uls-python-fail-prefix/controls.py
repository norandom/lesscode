"""Four read-time controls for R393; target tests are not rerun."""
import copy
import json
from pathlib import Path
from run import OUT, sha, verify

manifest = json.loads((OUT / 'manifest.json').read_text())
candidate = json.loads((OUT / 'candidate.json').read_text())
source = OUT / 'step/more_itertools/more.py'
worker = OUT / 'worker-step.json'
original = {p: p.read_bytes() for p in (source, worker)}
results = {}


def control(name, mutate, candidate_override=None):
    local = copy.deepcopy(manifest)
    try:
        mutate(local)
        try:
            verify(local, candidate=candidate if candidate_override is None else candidate_override)
        except ValueError as exc:
            results[name] = 'refused: ' + str(exc)
        else:
            raise AssertionError('accepted ' + name)
    finally:
        for path, content in original.items():
            path.write_bytes(content)


def changed_worker(local, change):
    data = json.loads(worker.read_text())
    change(data)
    worker.write_text(json.dumps(data, indent=2) + '\n')
    local['artifact_sha256']['worker-step.json'] = sha(worker)


control('mixed-attempt', lambda m: changed_worker(m, lambda w: w.update(attempt_id='0' * 32)))
control('changed-present-source', lambda m: source.write_bytes(original[source] + b'\n'))
control('missing-fault-frame', lambda m: changed_worker(m, lambda w: w['calls'].pop()))
false_complete = copy.deepcopy(candidate)
false_complete.update(status='complete', open=[])
control('false-complete', lambda m: None, false_complete)
assert all(p.read_bytes() == b for p, b in original.items())
verify(manifest, candidate=candidate)
(Path(__file__).with_name('decisions.json')).write_text(json.dumps(results, indent=2) + '\n')
print(json.dumps({'controls_refused': len(results), 'restored': 'accepted'}))
