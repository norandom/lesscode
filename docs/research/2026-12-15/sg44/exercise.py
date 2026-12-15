"""Build two pinned policies and score the same record/guard executable."""
from datetime import date, timedelta
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys

assert __debug__
trial = Path("/trial")
label = sys.argv[1]
work = trial / ("cases-" + label)
work.mkdir()
evidence = trial / "results/sg44" / label
evidence.mkdir()
inputs = trial / label
verifier = trial / "verifier/target/debug/verify"
os.environ.update(GIT_AUTHOR_NAME="Study", GIT_AUTHOR_EMAIL="study@localhost",
                  GIT_COMMITTER_NAME="Study", GIT_COMMITTER_EMAIL="study@localhost",
                  GIT_AUTHOR_DATE="2026-12-15T00:00:00Z", GIT_COMMITTER_DATE="2026-12-15T00:00:00Z")


def git(repo, *args):
    return sp.check_output(["git", *args], cwd=repo, timeout=30, text=True).strip()


def encode(row):
    return (json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n").encode()


def read(path):
    return json.loads(path.read_bytes())


def setup(target):
    repo = work / target
    if target == "reply":
        root = inputs / "sg39"
        request = read(inputs / "sg42/request.json")
        rev = request["pins"]["revision"]
        base = request["pins"]["base"]
        git(work, "clone", "-q", "-b", "trials/control", root / "trials.bundle", repo)
        git(repo, "branch", "main", base)
        git(repo, "switch", "-q", "--detach", rev)
        policy = dict(base=base, candidate=rev, declaration=".kiro/specs/replies/step.json",
                      directory=".kiro/specs/replies", ledger=".kiro/steps/ledger.jsonl",
                      format="Native")
    else:
        request = read(inputs / "csv/clean.request")
        policy = java_history(repo)
    policy.update(pins=request["pins"], files=request["files"])
    contract = evidence / (target + ".json")
    contract.write_bytes(encode(policy))
    return policy


def java_history(repo):
    java = trial / "java"
    git(work, "init", "-q", "-b", "main", repo)
    for name in ("GuardReplay.java", "LICENSE.txt", "NOTICE.txt", "protocol.md"):
        shutil.copy(java / name, repo)
    for arm in ("base", "clean"):
        shutil.copytree(java / arm / "java", repo / "src", dirs_exist_ok=True)
        git(repo, "add", ".")
        git(repo, "commit", "-qm", arm)
        if arm == "base":
            git(repo, "switch", "-qc", "candidate")
    return dict(base=git(repo, "rev-parse", "main"), candidate=git(repo, "rev-parse", "HEAD"),
                source="src/org/apache/commons/csv/CSVParser.java", declaration="protocol.md",
                directory="proofs/iterator", ledger="history/observations.jsonl", format="EvidenceOnly")


def invoke(ctx, mode, commit, expected):
    env = dict(os.environ, CONTRACT=str(ctx["policy"]), CONTRACT_SHA=ctx["sha"])
    args = [verifier, mode, ctx["selection"], ctx["plan"], ctx["date"]]
    if commit:
        args.append(commit)
    result = sp.run(args, cwd=ctx["repo"], capture_output=True, text=True, env=env, timeout=30)
    answer = result.stdout.strip()
    if answer != expected or result.returncode != int(expected.startswith("refused")):
        raise ValueError(f"{mode} expected {expected}, got {answer}, {result.stderr}")
    return answer


def context(target, policy):
    reply = target == "reply"
    repo = work / target
    source = inputs / ("sg39" if reply else "csv/results")
    clean = source / "selected/bundle"
    folder = repo / policy["directory"]
    shutil.copytree(clean, folder, dirs_exist_ok=True)
    contract = evidence / (target + ".json")
    selection = source / ("selected/end.json" if reply else "selected/selection")
    plan = source / "plan.json" if reply else clean / "plan"
    return dict(repo=repo, source=source, clean=clean, folder=folder, ledger=repo / policy["ledger"],
                policy=contract, sha=sha256(contract.read_bytes()).hexdigest(),
                selection=selection, plan=plan, date="2026-12-15")


def commit(ctx, case):
    repo = ctx["repo"]
    git(repo, "add", "-A")
    tree = git(repo, "write-tree")
    return git(repo, "commit-tree", tree, "-p", "HEAD", "-m", case)


def log(ctx, case, record, guard, rev):
    row = dict(target=ctx["repo"].name, case=case, record=record, guard=guard, commit=rev)
    with (evidence / "decisions.jsonl").open("ab") as stream:
        stream.write(encode(row))


def clean_control(ctx):
    line = ctx["ledger"]
    if ctx["repo"].name == "reply":
        expected = (ctx["source"] / "control.ledger").read_bytes()
        ctx["date"] = json.loads(expected)["date"]
    else:
        expected = encode(dict(kind="evidence-only", date=ctx["date"], previous="",
                               selection=read(ctx["selection"])))
    assert not line.exists()
    first = invoke(ctx, "record", None, "appended")
    assert line.read_bytes() == expected
    ctx["date"] = str(date.fromisoformat(ctx["date"]) + timedelta(days=1))
    invoke(ctx, "record", None, "unchanged")
    assert line.read_bytes() == expected
    rev = commit(ctx, "clean")
    answer = ctx["folder"] / ("solver.out" if ctx["repo"].name == "reply" else "difference.out")
    answer.write_bytes(b"sat\n")
    guard = invoke(ctx, "guard", rev, "accepted")
    shutil.copy(ctx["clean"] / answer.name, answer)
    (evidence / (ctx["repo"].name + ".ledger")).write_bytes(expected)
    log(ctx, "clean", first, guard, rev)
    line.unlink()
    ctx["expected"] = expected


def adverse(ctx, case, reason, guard_reason=None):
    line = ctx["ledger"]
    before = line.read_bytes() if line.exists() else None
    record = invoke(ctx, "record", None, "refused " + reason)
    assert (line.read_bytes() if line.exists() else None) == before
    if before is None:
        line.write_bytes(ctx["expected"])
    rev = commit(ctx, case)
    guard = invoke(ctx, "guard", rev, "refused " + (guard_reason or reason))
    assert line.read_bytes() == (before or ctx["expected"])
    log(ctx, case, record, guard, rev)
    line.unlink()


def artifacts(ctx, policy):
    for name in sorted(policy["files"] + ["manifest.json"]):
        path = ctx["folder"] / name
        path.unlink()
        adverse(ctx, "omit " + name, "inventory", "committed outputs")
        path.write_bytes((ctx["clean"] / name).read_bytes() + b" ")
        why = {"manifest.json": "manifest", "verdict.json": "verdict"}.get(name, "artifact bytes")
        adverse(ctx, "replace " + name, why)
        shutil.copy(ctx["clean"] / name, path)
    extra = ctx["folder"] / "extra"
    extra.write_text("undeclared")
    adverse(ctx, "extra", "inventory", "committed outputs")
    extra.unlink()
    ctx["ledger"].write_bytes(ctx["expected"] * 2)
    adverse(ctx, "duplicate", "ledger format")


def cross(ctx, other):
    adverse(dict(ctx, plan=other["plan"]), "foreign plan", "plan")
    adverse(dict(ctx, policy=other["policy"]), "swapped contract", "contract")
    mismatch = dict(ctx, policy=other["policy"], sha=other["sha"])
    adverse(mismatch, "wrong target", "selection inputs")
    previous = ctx["source"] / "first/bundle"
    shutil.copytree(previous, ctx["folder"], dirs_exist_ok=True)
    adverse(ctx, "previous complete bundle", "verdict")
    shutil.copytree(ctx["clean"], ctx["folder"], dirs_exist_ok=True)


policies = {key: setup(key) for key in ("reply", "csv")}
contexts = {key: context(key, value) for key, value in policies.items()}
for key, policy in policies.items():
    ctx = contexts[key]
    clean_control(ctx)
    artifacts(ctx, policy)
    cross(ctx, contexts["csv" if key == "reply" else "reply"])
    failed = ["fault", "stale", "positive"] if key == "csv" else ["retry"]
    for case in failed:
        selected = ctx["source"] / case / ("selection" if key == "csv" else "end.json")
        adverse(dict(ctx, selection=selected), case, "incomplete check")
    print(label, key, len(policy["files"]) + 1, "files challenged", flush=True)
    if key == "reply":
        for case in ("pending.json", "invalid/start.json"):
            adverse(dict(ctx, selection=inputs / "sg42" / case), case, "incomplete check")
