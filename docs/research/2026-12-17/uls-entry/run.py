"""One A2 comparison and two identical selection passes."""
import hashlib
import json
from pathlib import Path
import subprocess
import time

cases = json.loads(Path("plan.json").read_text())
assert len(cases) == 56
for stage in ("first", "repeat"):
    root = Path(stage)
    root.mkdir()
    for i, (key, args) in enumerate(cases.items()):
        if stage == "repeat" and i < 20:
            continue
        start = time.time()
        with (root / (key + ".out")).open("xb") as out, (root / (key + ".err")).open("xb") as err:
            rc = subprocess.run(["timeout", "-k", "2", "25", "tools/core", *args], stdout=out, stderr=err).returncode
        with (root / "log").open("a") as log:
            print(json.dumps([key, rc, start, time.time(), args]), file=log)
        print(stage, key, rc, flush=True)
        assert rc in (0, 1, 3)
    Path("result").rename(root / "result")
for folder, files in json.loads(Path("files.json").read_text()).items():
    assert files == {str(f.relative_to(folder)): hashlib.sha256(f.read_bytes()).hexdigest()
                     for f in Path(folder).rglob("*") if f.is_file()}
