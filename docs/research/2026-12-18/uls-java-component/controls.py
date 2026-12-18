from pathlib import Path
import json
import shutil
import subprocess

base = Path('/trial')
tool = '/trial/tools/core'
source = base / 'component'
prior = json.loads((base / 'leads.json').read_text())['snapshot']
rows = {}
selection = json.loads((base / 'selection.json').read_text())
without = base / 'controls' / 'without-test'
for entry in selection['selected']:
    if entry['kind'] == 'source':
        path = entry['path']
        target = without / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / path, target)
q = subprocess.run([tool, 'deconvolute', 'leads', str(without), 'java', 'add'],
                   capture_output=True, timeout=45, env={'PATH': '/absent', 'HOME': '/trial'})
rows['without_test'] = {'exit': q.returncode, 'stderr': q.stderr.decode()}
if q.returncode == 0:
    data = json.loads(q.stdout)
    rows['without_test'].update(leads=data['leads'], status=data['status'],
                                complete=data['complete'])
assert q.returncode == 0 and not rows['without_test']['leads']

for kind, path in [('source', 'org/apache/commons/collections4/queue/CircularFifoQueue.java'),
                   ('test', 'org/apache/commons/collections4/queue/CircularFifoQueueTest.java')]:
    copy = base / 'controls' / kind
    shutil.copytree(source, copy)
    target = copy / path
    target.write_bytes(target.read_bytes() + b'\n')
    q = subprocess.run([tool, 'deconvolute', 'leads', str(copy), 'java', 'add', prior],
                       capture_output=True, timeout=45, env={'PATH': '/absent', 'HOME': '/trial'})
    rows[kind] = {'exit': q.returncode, 'stderr': q.stderr.decode(), 'file': path}
    assert q.returncode != 0 and 'stale input' in q.stderr.decode(), rows[kind]
(base / 'controls.json').write_text(json.dumps(rows, indent=2) + '\n')
print(json.dumps(rows, indent=2))
