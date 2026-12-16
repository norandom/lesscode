"""Execute one frozen stage per invocation, never publishing a verdict."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import time

stage = sys.argv[1]
root = Path("/trial")
home = root / "session/ts"
repo = home / "unprotected"
work = home / "work"
log = root / "logs" / stage
log.mkdir(parents=True)
(root / "current").write_text(stage)
os.environ.update(HOME=str(home), LC_ALL="C.UTF-8", PYTHONDONTWRITEBYTECODE="1")
old = ["/bin/sh", "/trial/old.sh", "ts"]


def run(key, directory, args, limit=60):
    start = time.time_ns()
    result = subprocess.run(["timeout", "-k", "10", str(limit), *args], cwd=directory, capture_output=True)
    (log / (key + ".out")).write_bytes(result.stdout)
    (log / (key + ".err")).write_bytes(result.stderr)
    with (log / "log").open("a") as f:
        print(json.dumps([key, result.returncode, start, time.time_ns(), str(directory), args]), file=f)
    print(key, result.returncode, flush=True)
    return result.returncode


def direct():
    for name in ["reference", "candidate", "protected"]:
        folder = root / name
        shutil.copytree("frozen/ts/base", folder)
        if name == "candidate":
            shutil.copyfile("frozen/ts/fault", folder / "src/v4.ts")
        if name == "protected":
            shutil.copyfile("frozen/ts/regression", folder / "src/test/failure.test.ts")
        assert run(name + "-build", folder, old + ["build"]) == 0
        assert run(name + "-suite", folder, old + ["tests"]) == 0
    for name in ["clean", "silent", "stale", "reset"]:
        folder = root / ("plain-" + name)
        shutil.copytree("candidate", folder)
        seed(folder, name)
        run(name, folder, old + ["tests"])


def seed(folder, name):
    tests = folder / "dist/src/test"
    if name == "silent":
        shutil.copyfile(tests / "v4.test.js", tests / "retired.test.js")
    if name == "stale":
        shutil.copyfile("protected/dist/src/test/failure.test.js", tests / "failure.test.js")


def check():
    assert not (log / "check.out").exists()
    if stage != "clean":
        for worker in ["w1", "w2"]:
            folder = work / "step-run" / worker / "tree"
            tests = folder / "dist/src/test"
            if stage != "silent":
                filename = "retired.test.js" if stage == "stale" else "failure.test.js"
                shutil.move(tests / filename, log / (worker + "-" + filename))
            seed(folder, stage)
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
    assert head == "7cba1bf009629baa5f238beafb99e5412377fad4"
    decl = ".kiro/specs/trial/step.json"
    run("check", repo, ["/trial/tools/core", "step", "check", "--declaration", decl,
        "--work", str(work), "--workers", "2"], 360)
    for file in work.glob("*.json"):
        shutil.copyfile(file, log / file.name)
    for side in ["base-run", "step-run"]:
        for file in (work / side).glob("w*/manifest.json"):
            shutil.copyfile(file, log / (side + "-" + file.parent.name + ".json"))
    shutil.copytree(repo / ".kiro", log / "snapshot")


def modules():
    for arm in ["base", "changed", "missing", "repair"]:
        path = root / "arms" / arm
        if arm in {"changed", "repair"}:
            shutil.copytree("arms/base" if arm == "changed" else "arms/missing", path)
            handler = path / "dist/esm/uuid-bin.js"
            if arm == "changed":
                with handler.open("a") as f:
                    f.write("\n")
            else:
                handler.with_suffix(".js.withheld").rename(handler)
        args = ["/trial/tools/node", "dist/esm/bin/uuid", "v5", "example.com", "DNS"]
        for n in range(2):
            run(arm + str(n), path, args)
            run(arm + str(n) + "-seen", path, ["python3", "/kit/watch.py", *args])


if stage == "direct":
    direct()
elif stage in {"clean", "silent", "stale", "reset"}:
    check()
elif stage == "modules":
    modules()
