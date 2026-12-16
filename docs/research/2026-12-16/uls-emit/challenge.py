"""Contradict one link at a time in disposable copies of the late control."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

root = Path.cwd()
for case, expected in [("manifest", "worker manifest mismatch"),
                       ("load", "unexpected loaded bytes"), ("coverage", "load/coverage mismatch")]:
    with tempfile.TemporaryDirectory(dir=root) as scratch:
        tmp = Path(scratch)
        for folder in ["truth", "plain", "frozen", "logs/truth", "logs/plain-late"]:
            dest = tmp / folder
            dest.parent.mkdir(exist_ok=True)
            dest.symlink_to(root / folder)
        stage = tmp / "logs/late"
        shutil.copytree(root / "logs/late", stage)
        path = next(p.parent for p in sorted(stage.glob("*/call.json"))
                    if not json.loads(p.read_bytes())["stable"])
        proof = json.loads((path / "preflight.json").read_bytes())
        log = path / "load.jsonl"
        events = [json.loads(row) for row in log.read_bytes().splitlines()]
        pid, _, name, digest = next(row for row in events if row[1:3] == ["load", "dist/src/test/failure.test.js"])
        if case == "manifest":
            with (stage / (proof["build"] + ".json")).open("a") as f:
                f.write("\n")
        if case == "load":
            log.write_text(log.read_text().replace(f'"{name}","{digest}"', f'"{name}","{proof["seen"][name]}"'))
        if case == "coverage":
            next(path.glob(f"v8/coverage-{pid}-*.json")).unlink()
        trial = subprocess.run([sys.executable, "/study/audit.py", "late"], cwd=tmp,
                               capture_output=True, text=True)
        if trial.returncode != 1 or not trial.stderr.strip().endswith("AssertionError: " + expected):
            raise RuntimeError(trial.stderr)
        print(case, path.name, expected)
