"""Contradict separate disposable copies of a retained observation, verdict and coverage."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

root = Path.cwd()
for name in ["trace", "verdict", "coverage"]:
    with tempfile.TemporaryDirectory(dir=root) as folder:
        tmp = Path(folder)
        for part in ["logs", "review-work"]:
            shutil.copytree(root / part, tmp / part)
        (tmp / "frozen").symlink_to(root / "frozen")
        (tmp / "cases").symlink_to(root / "cases")
        if name == "trace":
            path = tmp / "logs/fault-trace.err"
            shutil.copyfile(root / "logs/original-trace.err", path)
            required = "unsign"
        elif name == "verdict":
            path = tmp / "logs/fault/specs/trial/verdict.json"
            shutil.copyfile(root / "logs/original/specs/trial/verdict.json", path)
            required = "revision"
        else:
            path = tmp / "review-work/obligation.json"
            path.write_text(path.read_text().replace('"unsupported"', '"covered"', 1))
            required = "coverage"
        run = subprocess.run([sys.executable, "-B", "/study/audit.py"], cwd=tmp,
                             capture_output=True, text=True)
        if run.returncode != 1 or "AssertionError" not in run.stderr or required not in run.stderr:
            raise RuntimeError(run.stdout + run.stderr)
        print(name, "rejected", run.stderr.strip().splitlines()[-1])
