"""One stage per invocation. Keep commands, worker inputs and results side by side."""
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
log = root / "logs" / stage
log.mkdir(parents=True)
(root / "current").write_text(stage)
os.environ.update(HOME=str(root), LC_ALL="C.UTF-8", PYTHONDONTWRITEBYTECODE="1")
(root / "retained").mkdir(exist_ok=True)
old = ["/bin/sh", "/trial/old.sh", "ts"]
suite = "dist/src/test/v4.test.js"
retired = "dist/src/test/retired.test.js"
failure = "dist/src/test/failure.test.js"
revisions = {"unprotected": "7cba1bf009629baa5f238beafb99e5412377fad4",
             "added": "c17b36d2b5699e43c2e1c09e3e0eddafee5f1ba0",
             "fixed": "4529355d2a48aa35dc8254e4bbc174853185952e"}


def run(key, path, args, timeout=60):
    start = time.time_ns()
    result = subprocess.run(["timeout", "-k", "10", str(timeout), *args], cwd=path, capture_output=True)
    (log / (key + ".out")).write_bytes(result.stdout)
    (log / (key + ".err")).write_bytes(result.stderr)
    with (log / "log").open("a") as f:
        print(json.dumps([key, result.returncode, start, time.time_ns(), str(path), args]), file=f)
    print(key, result.returncode, flush=True)
    return result.returncode


def inventory(folder):
    return {str(p.relative_to(folder)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(folder.rglob("*")) if p.is_file() and ".git" not in p.parts}


def seed(folder, arm):
    path = None
    if arm == "silent":
        path = shutil.copyfile(root / "truth/fault" / suite, folder / retired)
    if arm == "stale":
        extra = folder / retired
        if extra.exists():
            shutil.move(extra, log / (folder.parent.name + "-retired.js"))
        path = shutil.copyfile(root / "truth/fixed" / failure, folder / failure)
    if path:
        with (log / "seed").open("a") as f:
            print(json.dumps([str(path), hashlib.sha256(path.read_bytes()).hexdigest()]), file=f)


def direct(policy, arm):
    name = "added" if arm in {"added", "substitute"} else (
        "fixed" if arm in {"fixed", "missing", "restore"} else "fault")
    folder = root / "plain" / (policy + "-" + arm)
    shutil.copytree(root / "truth" / name, folder)
    seed(folder, arm)
    runner = ["/bin/sh", "/kit/" + policy + ".sh"]
    assert run(arm + "-build", folder, runner + ["build"]) == 0
    if arm == "missing":
        shutil.move(folder / failure, log / "missing.js")
    if arm == "substitute":
        shutil.copyfile(folder / suite, folder / failure)
    run(arm, folder, runner + ["tests"])


def check(policy, arm):
    name = "added" if arm == "added" else (
        "fixed" if arm in {"fixed", "missing", "restore"} else "unprotected")
    project = root / name
    work = root / "work" / policy
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=project, text=True).strip()
    assert head == revisions[name]
    if arm in {"silent", "stale"}:
        for i in [1, 2]:
            seed(work / "step-run" / f"w{i}" / "tree", arm)
    write = lambda file, obj: (log / file).write_text(json.dumps(obj, sort_keys=True))
    write("inputs.json", inventory(project / "src"))
    verdict = project / ".kiro/specs/trial/verdict.json"
    if verdict.exists():
        shutil.copyfile(verdict, log / "prior.json")
    rc = run("check", project, ["/trial/tools/core", "step", "check", "--declaration",
             ".kiro/specs/trial/step.json", "--work", str(work), "--workers", "2"], 360)
    assert rc in (0, 1, 2) and verdict.exists()
    assert json.loads(verdict.read_text())["revision"] == head
    assert verdict.stat().st_mtime_ns >= json.loads((log / "log").read_text())[2]
    for path in work.glob("*.json"):
        shutil.copyfile(path, log / path.name)
    shutil.copytree(project / ".kiro", log / "snapshot")


if stage == "truth":
    for name in ["reference", "fault", "added", "fixed"]:
        folder = root / "truth" / name
        shutil.copytree("frozen/ts/base", folder)
        if name in {"fault", "added"}:
            shutil.copyfile("frozen/ts/fault", folder / "src/v4.ts")
        if name in {"added", "fixed"}:
            shutil.copyfile("frozen/ts/regression", folder / "src/test/failure.test.ts")
        assert run(name + "-build", folder, old + ["build"]) == 0
        run(name, folder, old + ["tests"])
elif stage.startswith("plain-"):
    _, policy, group = stage.split("-")
    for arm in {"normal": ["warm", "silent", "stale", "added", "fixed"],
                "missing": ["missing"], "restore": ["restore"], "substitute": ["substitute"]}[group]:
        direct(policy, arm)
else:
    check(*stage.split("-"))
