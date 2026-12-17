import json
from pathlib import Path
import subprocess
import time

check = """import assert from 'node:assert/strict';
import version from './src/version.js';
import NIL from './src/nil.js';
assert.equal(version(NIL), 0);
assert.throws(() => version('invalid uuid string'), {name: 'TypeError', message: 'Invalid UUID'});"""
for key in ["baseline", "version2", "restored"]:
    project = Path("projects", key)
    original = Path("corpus/js/src/version.js")
    expected = next(Path("runs/version").glob("mutant_0002_*")) if key == "version2" else original
    assert (project / "src/version.js").read_bytes() == expected.read_bytes()
    args = ["/trial/tools/node", "--input-type=module", "-e", check]
    start = time.time()
    p = subprocess.run(["timeout", "15", *args], cwd=project, capture_output=True)
    label = "message-" + key
    with Path("runs/calls").open("a") as log:
        print(json.dumps([label, p.returncode, start, time.time(), args, str(project)]), file=log)
    Path("runs", label + ".out").write_bytes(p.stdout)
    Path("runs", label + ".err").write_bytes(p.stderr)
    print(label, p.returncode)
