"""Run once per stage. Leave the workers intact for later stages."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

root = Path("/trial")
stage = sys.argv[1]
arm = stage.removeprefix("plain-")
log = root / "logs" / stage
log.mkdir()
(root / "current").write_text(stage)
os.environ.update(HOME=str(root), LC_ALL="C.UTF-8", PYTHONDONTWRITEBYTECODE="1")
work = root / "work/emit"
names = {"warm": "fault", "silent": "fault", "stale": "fault", "added": "added",
         "fixed": "fixed", "old": "fixed", "missing": "fixed", "early": "added",
         "late": "added", "recover": "added", "restore": "fixed"}
name = names[arm]
revisions = {"fault": "7cba1bf009629baa5f238beafb99e5412377fad4",
             "added": "c17b36d2b5699e43c2e1c09e3e0eddafee5f1ba0",
             "fixed": "4529355d2a48aa35dc8254e4bbc174853185952e"}


def run(key, path, args, timeout=60):
    start = time.time_ns()
    result = subprocess.run(["timeout", "-k", "10", str(timeout), *args], cwd=path, capture_output=True)
    (log / (key + ".out")).write_bytes(result.stdout)
    (log / (key + ".err")).write_bytes(result.stderr)
    with (log / "log").open("a") as f:
        print(json.dumps([key, result.returncode, start, time.time_ns(), str(path), args]), file=f)
    print(stage, key, result.returncode, flush=True)
    return result.returncode


def seed(tree):
    tests = tree / "dist/src/test"
    if arm == "silent":
        shutil.copyfile(root / "truth/fault/dist/src/test/v4.test.js", tests / "retired.test.js")
    if arm == "stale":
        (tests / "retired.test.js").unlink(missing_ok=True)
        shutil.copyfile(root / "truth/fixed/dist/src/test/failure.test.js", tests / "failure.test.js")


if stage.startswith("plain-"):
    tree = root / "plain" / arm
    shutil.copytree(root / "truth" / name, tree)
    seed(tree)
    runner = ["/bin/sh", "/kit/runner.sh", "ts"]
    assert run("build", tree, runner + ["build"]) == 0
    run("tests", tree, runner + ["tests"])
else:
    project = root / ("unprotected" if name == "fault" else name)
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=project, text=True).strip()
    assert head == revisions[name]
    if arm in {"silent", "stale"}:
        for i in [1, 2]:
            seed(work / "step-run" / f"w{i}" / "tree")
    inputs = {str(f.relative_to(project)): hashlib.sha256(f.read_bytes()).hexdigest()
              for f in project.glob("src/**/*.ts")}
    (log / "inputs.json").write_text(json.dumps(inputs))
    verdict = project / ".kiro/specs/trial/verdict.json"
    if verdict.exists():
        shutil.copyfile(verdict, log / "prior.json")
    rc = run("check", project, ["/trial/tools/core", "step", "check", "--declaration",
             ".kiro/specs/trial/step.json", "--work", str(work), "--workers", "2"], 360)
    assert rc in (0, 1) and verdict.exists()
    assert json.loads(verdict.read_text())["revision"] == head
    assert verdict.stat().st_mtime_ns >= json.loads((log / "log").read_text())[2]
    for path in work.glob("*.json"):
        shutil.copyfile(path, log / path.name)
    shutil.copytree(project / ".kiro", log / "snapshot")
