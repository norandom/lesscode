"""Fixture driver and scorer. Rust receives the request, never the expected decision."""
from pathlib import Path
import json
import subprocess as sp

root = Path("/trial")
source = root / "results/sg39"
binary = root / "verifier/target/debug/lifecycle"
plan = source / "plan.json"
selected = source / "selected/end.json"
date = json.loads((source / "control.ledger").read_bytes())["date"]
spec = ".kiro/specs/replies/"
ledger = ".kiro/steps/ledger.jsonl"


def git(repo, *args):
    sp.run(["git", *args], cwd=repo, check=True, timeout=30)


def expect(repo, request, answer, commit=None):
    action = "guard" if commit else "record"
    args = [binary, action, *request, date]
    if commit:
        args.append(commit)
    result = sp.run(args, cwd=repo, stdout=sp.PIPE, text=True, timeout=30)
    actual = result.stdout.strip()
    print(repo.name, action, commit or "-", actual, flush=True)
    if actual != answer or result.returncode != int(answer.startswith("refused")):
        raise ValueError(f"{repo.name} expected {answer!r}, got {actual!r}, exit {result.returncode}")


def snapshot(repo):
    path = repo / ledger
    return path.read_bytes() if path.exists() else None


def prepare(name, row):
    repo = root / "matrix" / name
    git(root, "clone", "-q", "-b", "trials/" + name, source / "trials.bundle", repo)
    git(repo, "branch", "main", row["base"])
    # The committed answer stays unchanged while the working answer is different.
    path = repo / spec / "solver.out"
    path.write_text("sat\n" if name == "control" else "unsat\n")
    return repo


def compare(name):
    row = json.loads((source / (name + ".json")).read_bytes())
    selection = {"failed-retry": source / "retry/end.json",
                 "no-selection": root / "absent-selection"}.get(name, selected)
    request = (selection, plan)
    repo = prepare(name, row)
    expect(repo, request, row["guard"], row["commit"])
    git(repo, "switch", "-q", "--discard-changes", "--detach", "HEAD^")
    git(repo, "restore", "--source=" + row["commit"], "--", spec)
    if row["before"] is not None:
        git(repo, "restore", "--source=" + row["commit"], "--", ledger)
    before = snapshot(repo)
    expect(repo, request, row["record"])
    if name == "control":
        if before is not None or snapshot(repo) != (source / "control.ledger").read_bytes():
            raise ValueError("ledger mismatch")
        repeat(repo, request)
    elif snapshot(repo) != before:
        raise ValueError("refusal changed ledger")


def repeat(repo, request):
    before = snapshot(repo)
    expect(repo, request, "unchanged")
    if snapshot(repo) != before:
        raise ValueError("duplicate append")


def additional():
    repo = root / "matrix/control"
    before = snapshot(repo)
    commit = json.loads((source / "control.json").read_bytes())["commit"]
    for row in json.loads((source / "guards.json").read_bytes()).values():
        expect(repo, (selected, plan), row["guard"], row["commit"])
    changed = root / "matrix/edited-plan"
    changed.write_bytes(plan.read_bytes() + b" ")
    expect(repo, (selected, changed), "refused plan")
    expect(repo, (selected, changed), "refused plan", commit)
    path = repo / spec / "solver.out"
    path.unlink()
    path.symlink_to(source / "selected/bundle/solver.out")
    expect(repo, (selected, plan), "refused output mode")
    expect(repo, (selected, plan), "accepted", commit)
    if snapshot(repo) != before:
        raise ValueError("extra probe changed ledger")


names = list(json.loads((source / "challenges.json").read_bytes()))
names += "mode manifest receipt verdict conflict no-selection failed-retry".split()
(root / "matrix").mkdir()
for case in names:
    compare(case)
additional()
print("Matched 16 pairs, one repeat, five extra trees and four additional decisions.")
