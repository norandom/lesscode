from pathlib import Path
import json
import shutil
import subprocess

root = Path('/trial')
base = root / 'sources' / 'ts'
prior = json.loads((root / 'ts-leads.json').read_text())['output']['snapshot']
rows = {}
for kind, relative in [('source', 'src/lib/Queue.ts'), ('test', 'src/test/queueTest.ts')]:
    copy = root / 'controls' / kind
    shutil.copytree(base, copy)
    target = copy / relative
    target.write_bytes(target.read_bytes() + b'\n')
    p = subprocess.run(['/trial/tools/core', 'deconvolute', 'leads', str(copy),
                        'typescript', 'dequeue', prior], capture_output=True,
                       timeout=45, env={'PATH': '/absent', 'HOME': '/trial'})
    rows[kind] = {'exit': p.returncode, 'stderr': p.stderr.decode(), 'file': relative}
    assert p.returncode != 0 and 'stale input' in p.stderr.decode(), rows[kind]
(root / 'controls.json').write_text(json.dumps(rows, indent=2) + '\n')
print(json.dumps(rows, indent=2))
