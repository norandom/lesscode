"""One isolated language and stage per invocation, with no external remotes."""
import datetime
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

lang, stage = sys.argv[1:]
root = Path("/trial")
kit = Path("/kit")
frozen = root / "frozen" / lang
area = root / "session" / lang
out = root / "receipts" / lang
out.mkdir(parents=True, exist_ok=True)
area.mkdir(parents=True, exist_ok=True)
work = area / "work"
spec = json.loads((frozen / "spec.json").read_text())
cfg = spec["config"]
site = spec["site"]
function = spec["function"]
os.environ.update(HOME=str(area), PYTHONDONTWRITEBYTECODE="1", LC_ALL="C.UTF-8",
                  GIT_AUTHOR_NAME="Study", GIT_COMMITTER_NAME="Study",
                  GIT_AUTHOR_EMAIL="study@localhost", GIT_COMMITTER_EMAIL="study@localhost")
cli = ["/trial/tools/core", "step"]
decl = ".kiro/specs/trial/step.json"
now = lambda: datetime.datetime.now(datetime.timezone.utc).isoformat()


def call(key, cwd, args, timeout=60):
    start = now()
    before = {p: p.stat().st_mtime_ns for p in work.glob("*.json")}
    with (out / (key + ".out")).open("xb") as stdout, (out / (key + ".err")).open("xb") as stderr:
        code = subprocess.run(["timeout", "-k", "10", str(timeout), *args], cwd=cwd,
                              stdout=stdout, stderr=stderr).returncode
    with (out / "log").open("a") as log:
        print(json.dumps([key, start, now(), code, str(cwd), list(map(str, args))]), file=log)
    for p in work.glob("*.json"):
        if p.stat().st_mtime_ns != before.get(p):
            dest = out / "native" / key
            dest.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, dest / p.name)
    print(lang, key, code, flush=True)
    return code


def git(repo, *args):
    return subprocess.check_output(["git", *args], cwd=repo, text=True).strip()


def commit(repo, label):
    git(repo, "add", ".")
    git(repo, "commit", "-qm", label)
    head = git(repo, "rev-parse", "HEAD")
    with (out / "history").open("a") as f:
        print(repo.name, head, label, file=f)
    return head


def create(tag):
    repo = area / tag
    shutil.copytree(frozen / "base", repo)
    git(repo, "init", "-q", "-b", "main")
    return repo, commit(repo, "reference")


def direct():
    for arm in ["base", "equivalent", "fault", "protected", "caught", "repair"]:
        path = area / arm
        shutil.copytree(frozen / "base", path)
        if arm in {"fault", "caught"}:
            shutil.copyfile(frozen / "fault", path / site)
        if arm == "equivalent":
            shutil.copyfile(frozen / "equivalent", path / site)
        if arm in {"protected", "caught", "repair"}:
            shutil.copyfile(frozen / "regression", path / spec["regression"])
        if cfg["build"] and call(arm + "-build", path, cfg["build"]):
            continue
        call(arm + "-tests", path, cfg["test"])
        if arm in {"base", "equivalent", "fault", "repair"}:
            call(arm + "-oracle", path, ["/bin/sh", "/kit/runner.sh", lang, "oracle"])


def snapshot(repo, tag):
    target = out / tag
    shutil.copytree(repo / ".kiro", target)
    (target / "commits").write_text(git(repo, "log", "--format=%H %T %s") + "\n")


def check(tag, repo):
    rc = call(tag, repo, cli + ["check", "--declaration", decl, "--work", work, "--workers", "2"], 420)
    snapshot(repo, tag)
    return rc


def ordinary(tag, protected):
    repo, base = create(tag)
    doc = dict(step="trial", spec="trial", branch="main", base=base, language=cfg["language"],
               scope=cfg["files"], test_paths=cfg["test_paths"], focus={site: [function]},
               test=cfg["test"], build=cfg["build"], run=spec["options"], max_token_growth=40,
               outputs=dict(verdict=".kiro/specs/trial/verdict.json",
                            evidence=".kiro/specs/trial/evidence.json", ledger=".kiro/ledger.jsonl"))
    (repo / decl).parent.mkdir(parents=True)
    (repo / decl).write_text(json.dumps(doc, indent=2) + "\n")
    commit(repo, "declare")
    if protected:
        shutil.copyfile(frozen / "regression", repo / spec["regression"])
        commit(repo, "regression")
    shutil.copyfile(frozen / "fault", repo / site)
    commit(repo, "omit effect")
    rc = check(tag, repo)
    if not protected or rc != 1:
        return
    if check("repeat", repo) != 1:
        return
    shutil.copyfile(frozen / "base" / site, repo / site)
    commit(repo, "restore exact source")
    if check("restored", repo):
        return
    if call("record", repo, cli + ["record", "--declaration", decl]):
        return
    commit(repo, "record evidence")
    snapshot(repo, "recorded")
    if call("guard", repo, cli + ["guard", "--branch", "main"]):
        return
    shutil.copyfile(frozen / "equivalent", repo / site)
    commit(repo, "stale source")
    call("stale-guard", repo, cli + ["guard", "--branch", "main"])
    call("stale-record", repo, cli + ["record", "--declaration", decl])


def plan():
    repo, _ = create("stage")
    config = out / "config.json"
    config.write_text(json.dumps(dict(cfg, source_root=str(repo)), indent=2))
    args = ["--config", config, "--work", work, "--out", out / "plan.json", "--workers", "2"]
    rc = call("plan", repo, cli + ["plan", *args], 300)
    if rc:
        return
    run = work / "plan-run.json"
    shutil.copyfile(run, out / run.name)
    call("begin", repo, cli + ["protect", "begin", "--plan", out / "plan.json", "--config",
         config, "--spec", "trial", "--branch", "main", "--function", site + ":" + function])
    if (repo / decl).exists():
        commit(repo, "protection declaration")
        snapshot(repo, "begin")


def protect():
    repo = area / "stage"
    if not (repo / decl).exists():
        return
    shutil.copyfile(frozen / "regression", repo / spec["regression"])
    commit(repo, "regression")
    mutations = json.loads((out / "plan-run.json").read_text())["mutants"]
    missed = [m["number"] for m in mutations if m["class"] == "survived"]
    if missed:
        call("pin", repo, cli + ["pin", "--declaration", decl, "--fault", str(min(missed)),
             "--work", work, "--workers", "2", "--out", out / "pin.json"], 300)
    code = check("protection", repo)
    if code in {0, 1}:
        call("result", repo, cli + ["protect", "result", "--declaration", decl, "--out", out / "result.json"])


if stage == "direct":
    direct()
elif stage == "plan":
    plan()
elif stage == "protect":
    protect()
elif stage in {"unprotected", "guarded"}:
    ordinary(stage, stage == "guarded")
elif stage == "finish":
    repo = area / "stage"
    verdict = ".kiro/specs/trial/verdict.json"
    assert (repo / verdict).read_bytes() == (out / "protection/specs/trial/verdict.json").read_bytes()
    assert git(repo, "status", "--porcelain", "--untracked-files=all") == "?? " + verdict
    commit(repo, "commit verdict")
    snapshot(repo, "committed")
    call("finish", repo, cli + ["protect", "result", "--declaration", decl, "--out", out / "finish.json"])
elif stage == "clean" and lang == "ts":
    repo = area / "unprotected"
    old = json.loads((out / "unprotected/specs/trial/verdict.json").read_text())
    assert old["revision"] == git(repo, "rev-parse", "HEAD")
    assert not work.exists()
    check("clean", repo)
