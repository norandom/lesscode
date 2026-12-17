"""One independent step per working copy. Preserve command streams and receipts."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

root = Path("/trial")
logs = root / "logs"
logs.mkdir(exist_ok=True)
os.environ.update(HOME=str(root), PYTHONDONTWRITEBYTECODE="1", LC_ALL="C.UTF-8",
                  GIT_AUTHOR_DATE="2026-12-17T07:22:00Z", GIT_COMMITTER_DATE="2026-12-17T07:22:00Z")
core = "/trial/tools/core"
decl = ".kiro/specs/trial/step.json"
site = "src/itsdangerous/serializer.py"
cases = {"original": "600816e", "equivalent": "600816e", "fault": "79e1128",
         "protected": "b6246af", "repair": "a5c836c"}


def git(tree, *args):
    return subprocess.check_output(["git", "-c", "user.name=Trial", "-c", "user.email=trial@localhost",
                                    *args], cwd=tree, text=True).strip()


def commit(tree, message):
    git(tree, "add", ".")
    git(tree, "commit", "-qm", message)
    return git(tree, "rev-parse", "HEAD")


def freeze(tree, label):
    git(tree, "bundle", "create", str(logs / (label + ".bundle")), "main")
    return git(tree, "rev-parse", "HEAD")


def invoke(key, tree, args, limit):
    assert not (logs / (key + ".out")).exists()
    start = time.time_ns()
    run = subprocess.run(["timeout", "-k", "10", str(limit), *args], cwd=tree, capture_output=True)
    (logs / (key + ".out")).write_bytes(run.stdout)
    (logs / (key + ".err")).write_bytes(run.stderr)
    with (logs / "commands").open("a") as out:
        print(json.dumps([key, run.returncode, start, time.time_ns(), str(tree), args]), file=out)
    print(key, run.returncode, flush=True)
    return run.returncode


def setup():
    heads = {}
    for case, rev in cases.items():
        tree = root / case
        archive = "guarded" if case in {"protected", "repair"} else "unprotected"
        tree.mkdir()
        git(tree, "init", "-qb", "main")
        git(tree, "fetch", "-q", str(root / "receipts/py" / (archive + ".bundle")), "main")
        git(tree, "switch", "-qc", "main", rev)
        if case == "equivalent":
            shutil.copyfile("frozen/py/equivalent", tree / site)
            commit(tree, "Equivalent trailing newline")
        heads[case] = freeze(tree, case)
    tree = root / "review"
    shutil.copytree("frozen/py/base", tree)
    (tree / ".kiro").mkdir()
    (tree / "review").mkdir()
    shutil.copyfile("cases/py/src/observe.py", tree / "review/observe.py")
    shutil.copyfile("/kit/project.py", tree / "review/project.py")
    step = json.loads((root / "original" / decl).read_bytes())
    policy = dict(schema=1, branch="main", step="trial", observer="python-cursor-study",
                  sources=["src"], tests=step["test_paths"], build_inputs=["pyproject.toml"],
                  observer_source="review/observe.py", projection="review/project.py",
                  tools={"python": "3.11.2", "pytest": "9.1.1", "pytest-xdist": "3.8.0"},
                  pairs=[dict(component="itsdangerous", language="python", location=f, crossing=False,
                              observations=["return or error", "stream cursor", "signer selection"])
                         for f in step["scope"]])
    (tree / ".kiro/observers.json").write_text(json.dumps([policy], indent=2))
    git(tree, "init", "-qb", "main")
    step.update(base=commit(tree, "Freeze Python observation request"), observer=policy["observer"])
    (tree / decl).parent.mkdir(parents=True)
    (tree / decl).write_text(json.dumps(step, indent=2))
    commit(tree, "Declare Python load check")
    heads["review"] = freeze(tree, "review")
    (logs / "heads.json").write_text(json.dumps(heads, indent=2))


def direct():
    for case in cases:
        tree = root / case
        assert invoke(case + "-tests", tree, ["/bin/sh", "/kit/runner.sh", "py", "tests"], 90) == int(case == "protected")
        for mode in ["plain", "trace"]:
            assert invoke(case + "-" + mode, tree, ["env", "PYTHONPATH=src", "python3", "-P",
                          "/trial/cases/py/src/observe.py", "challenge", mode], 30) == 0
    data = (logs / "original-plain.out").read_text().splitlines()
    assert data[5] == "cursor 3"
    (logs / "withheld.txt").write_text("\n".join(data[:5] + data[6:]) + "\n")


def structural():
    tree = root / "original"
    config = json.loads((tree / decl).read_bytes())
    for name in ["load", "loads"]:
        invoke("discover-" + name, tree, [core, "deconvolute", "discover", "--lang", "python",
               "--root", ".", "--source-root", "src", "--test-root", "tests", "--reference",
               "pyproject.toml", "--file", site, "--function", name, "--line",
               "347" if name == "load" else "330"], 60)
    for case in ["original", "fault"]:
        tree = root / ("scope-" + case)
        shutil.copytree("cases/py", tree)
        shutil.copyfile(root / case / site, tree / site)
        files = config["scope"] + ["tests/test_itsdangerous/test_serializer.py", "src/observe.py"]
        args = [core, "deconvolute", "measure-scope", "--lang", "python", "--root", "."]
        invoke("scope-" + case, tree, args + [v for f in files for v in ("--file", f)], 60)
        invoke("analyse-" + case, tree, [core, "deconvolute", "analyze", "--lang", "python",
                                        "--source", site], 60)


def ordinary(case):
    tree = root / case
    assert not git(tree, "status", "--porcelain")
    work = root / "work" / case
    args = [core, "step", "check", "--declaration", decl, "--work", str(work), "--workers", "2"]
    rc = invoke("check-" + case, tree, args, 240)
    shutil.copytree(tree / ".kiro", logs / case)
    for p in work.glob("*.json"):
        shutil.copyfile(p, logs / case / p.name)
    assert rc == int(case == "protected")


def reviewed():
    tree = root / "review"
    assert not git(tree, "status", "--porcelain")
    args = [core, "step", "plan", "--declaration", decl, "--work", "/trial/review-work",
            "--out", str(logs / "plan.json"), "--workers", "2", "--solver-path", "/trial/tools/z3"]
    invoke("review-plan", tree, args, 240)


for stage in sys.argv[1:]:
    if stage in cases:
        ordinary(stage)
    else:
        {"setup": setup, "direct": direct, "structural": structural, "review": reviewed}[stage]()
