"""R385 five independent read controls; never reruns the target test."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

parser = argparse.ArgumentParser()
parser.add_argument('--out', required=True, type=Path)
args = parser.parse_args()
out = args.out.resolve(strict=True)
run = Path(__file__).with_name('run.py')
source = out / 'source/more_itertools/more.py'
worker = out / 'worker.json'
manifest = out / 'manifest.json'
record = out / 'record.json'
original = {p: p.read_bytes() for p in (source, worker, manifest, record)}
results = {}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def trial(name, change, extra=()):
    try:
        change()
        process = subprocess.run([sys.executable, str(run), 'verify', '--out', str(out),
                                  *extra], capture_output=True, text=True, timeout=30)
        results[name] = {'exit': process.returncode, 'stderr': process.stderr.strip()}
        assert process.returncode == 3 and process.stderr.startswith('refused:'), name
    finally:
        for path, data in original.items():
            path.write_bytes(data)


trial('changed-present-source', lambda: source.write_bytes(original[source] + b'\n'))


def worker_change(mutate):
    value = json.loads(original[worker]); mutate(value)
    worker.write_text(json.dumps(value) + '\n')
    stated = json.loads(original[manifest])
    stated['artifact_sha256']['worker.json'] = sha(worker)
    manifest.write_text(json.dumps(stated) + '\n')


trial('changed-worker-attempt', lambda: worker_change(
    lambda x: x.update(attempt_id='0' * 32)))
trial('missing-executed-frame', lambda: worker_change(
    lambda x: x['calls'].pop()))


def changed_manifest_digest():
    value = json.loads(original[manifest])
    value['artifact_sha256']['native.json'] = '0' * 64
    manifest.write_text(json.dumps(value) + '\n')


trial('changed-manifest-digest', changed_manifest_digest)


def false_complete():
    value = json.loads(original[record]); value.update(status='complete', open=[])
    (out / 'false-complete.json').write_text(json.dumps(value) + '\n')


trial('false-complete-record', false_complete,
      ('--expect-record', str(out / 'false-complete.json')))
assert all(path.read_bytes() == data for path, data in original.items())
(out / 'controls.json').write_text(json.dumps(results, indent=2) + '\n')
print(json.dumps(results, indent=2))
