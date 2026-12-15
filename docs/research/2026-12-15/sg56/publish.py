"""Detached evidence commits keep the checked revision available for an identical retry."""
from pathlib import Path
import os
import shutil
import subprocess as sp
import sys

assert __debug__
trial_dir = Path("/trial")
repo = trial_dir / "repo"
spec = repo / ".kiro/specs/thresholds"
ledger = repo / ".kiro/steps/ledger.jsonl"
a = trial_dir / "a"
proofs = trial_dir / "out"
index = dict(os.environ, GIT_INDEX_FILE="/trial/control.index")


def git(*args):
    return sp.check_output(["git", *args], cwd=repo, env=index, text=True, timeout=30).strip()


def snapshot(name):
    git("read-tree", "HEAD")
    git("add", "--", ".kiro")
    commit = git("commit-tree", git("write-tree"), "-p", "HEAD", "-m", name)
    git("branch", name, commit)
    print("tree", name, commit, git("rev-parse", commit + "^{tree}"), flush=True)
    return commit


def contents():
    return ledger.read_bytes() if ledger.exists() else None


def gate(label, accepted, *args):
    before = contents()
    cmd = ["/trial/gate", *args]
    p = sp.run(cmd, cwd=repo, capture_output=True, timeout=30)
    log = p.stdout + p.stderr
    (a / (label + ".log")).write_bytes(log)
    print(label, args, p.returncode, log[:170], flush=True)
    assert (p.returncode == 0) == accepted
    if accepted:
        assert b"accepted" in log or b"recorded" in log
    else:
        assert p.returncode == 1 and log.startswith(b"refused ")
        assert contents() == before


def alter(label, path, replacement, commit_change=True):
    original = path.read_bytes()
    assert original != replacement
    if replacement is None:
        path.unlink()
    else:
        path.write_bytes(replacement)
    try:
        gate(label + "-record", False, "record")
        if contents():
            commit = snapshot(label) if commit_change else "repeat-clean"
            gate(label + "-guard", False, "guard", commit)
    finally:
        path.write_bytes(original)


def publish(trial):
    assert contents() is None
    alter(trial + "-absent", spec / "receipt.json", None)
    alter(trial + "-other-query", spec / "query.smt2", (proofs / "literal/query.smt2").read_bytes())
    gate(trial + "-append", True, "record")
    row = contents()
    assert row and len(row.splitlines()) == 1
    gate(trial + "-unchanged", True, "record")
    assert contents() == row
    commit = snapshot(trial + "-clean")
    gate(trial + "-accepted", True, "guard", commit)
    target = a / trial / "published"
    shutil.copytree(spec, target)
    (a / trial / "ledger").write_bytes(row)
    if trial == "repair":
        for path in spec.iterdir():
            if path.name != "step.json":
                path.unlink()
        ledger.unlink()
        assert not sp.check_output(["git", "status", "--porcelain"], cwd=repo)


def challenge():
    old = a / "repair/published"
    alter("missing", spec / "query.out", None)
    alter("altered", spec / "query.out", b"sat\n")
    alter("swapped", spec / "query.smt2", (proofs / "literal/query.smt2").read_bytes())
    alter("earlier", spec / "start.json", (old / "start.json").read_bytes())
    alter("receipt", spec / "receipt.json", (proofs / "literal/receipt.json").read_bytes())
    alter("capture", proofs / "repeat/base.ir.json", b"{}", False)
    current = a / "repeat/published"
    assert (current / "start.json").read_bytes() != (old / "start.json").read_bytes()
    shutil.copytree(old, spec, dirs_exist_ok=True)
    gate("old-record", False, "record")
    gate("old-guard", False, "guard", "repair-clean")
    shutil.copytree(current, spec, dirs_exist_ok=True)
    gate("restored", True, "guard", "repeat-clean")
    ledger.rename(a / "saved-ledger")
    for path in spec.iterdir():
        if path.name != "step.json":
            path.unlink()
    p = sp.run(["/trial/gate", "interrupt", "interrupted"], cwd=repo, capture_output=True)
    (a / "interrupt.log").write_bytes(p.stdout + p.stderr)
    assert p.returncode == 2
    shutil.copytree(current, spec, dirs_exist_ok=True)
    (a / "saved-ledger").rename(ledger)
    gate("interrupted-record", False, "record")
    gate("interrupted-guard", False, "guard", "repeat-clean")
    assert b"incomplete check" in (a / "interrupted-guard.log").read_bytes()
    git("bundle", "create", str(a / "history.bundle"), "--branches")


if __name__ == "__main__":
    publish(sys.argv[1])
    if sys.argv[1] == "repeat":
        challenge()
