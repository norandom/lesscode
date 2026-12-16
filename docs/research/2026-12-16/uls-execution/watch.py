"""Add two independent observations to a foreground call, retaining its streams and exit."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import time

root = Path("/trial")
cwd = Path.cwd()
stage = (root / "current").read_text()
start = time.time_ns()
dest = root / "logs" / stage / str(start)
dest.mkdir()
env = dict(os.environ, WATCH=str(dest), NODE_OPTIONS="--import=/kit/hook.mjs",
           NODE_V8_COVERAGE=str(dest / "v8"))


def snapshot():
    return {str(p): sha256(p.read_bytes()).hexdigest() for p in sorted(Path("dist").rglob("*"))
            if p.is_file()}


files = snapshot()
completed = subprocess.run(sys.argv[1:], env=env, capture_output=True)
(dest / "out").write_bytes(completed.stdout)
(dest / "err").write_bytes(completed.stderr)
record = dict(stage=stage, start=start, end=time.time_ns(), cwd=str(cwd), argv=sys.argv[1:],
              code=completed.returncode, files=files, stable=files == snapshot())
(dest / "call.json").write_text(json.dumps(record, sort_keys=True))
sys.stdout.buffer.write(completed.stdout)
sys.stderr.buffer.write(completed.stderr)
sys.exit(completed.returncode)
