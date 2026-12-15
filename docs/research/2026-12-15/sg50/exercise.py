"""Submit SG49 trees and single changes to both Rust operations."""
import os
import subprocess
from datetime import datetime, timezone

from capture import (archive, clean, contract, current, digest, directory, git, ledger,
                     out, plan, prepare, read, repo, root, write)

binary = root / "verifier/target/debug/verify"
row = repo / ledger
spec = repo / directory
expected = (archive / "first.ledger").read_bytes()


def invoke(action, case, result, revision=None, date="2026-12-15"):
    args = [binary, action, current, plan, date]
    if revision:
        args.append(revision)
    before = row.read_bytes() if row.exists() else None
    proc = subprocess.run(args, cwd=repo, capture_output=True, text=True, timeout=30)
    print(case, action, revision or "-", proc.returncode, proc.stdout.strip(), proc.stderr.strip())
    assert proc.returncode == int(result.startswith("refused ")) and proc.stdout == result + "\n"
    after = row.read_bytes() if row.exists() else None
    assert after == (expected if result == "appended" else before)


def restore():
    git("restore", "--source", clean, "--staged", "--worktree", "--", ".kiro")
    assert git("write-tree") == git("rev-parse", clean + "^{tree}")


def success():
    restore()
    row.unlink()
    invoke("record", "clean", "appended")
    (out / "first.ledger").write_bytes(row.read_bytes())
    invoke("record", "repeat", "unchanged", date="2026-12-16")
    assert row.read_bytes() == (archive / "repeat.ledger").read_bytes()
    (out / "repeat.ledger").write_bytes(row.read_bytes())
    (spec / "query.smt2").write_bytes((archive / "missed/query.smt2").read_bytes())
    invoke("guard", "clean", "accepted", clean)


def submission(case, path, data, original):
    restore()
    if data is None:
        path.unlink()
    else:
        path.write_bytes(data)
    git("add", "-A", ".kiro")
    tree = git("write-tree")
    assert git("diff", "--cached", "--name-only", clean) == str(path.relative_to(repo))
    if original:
        assert tree == git("rev-parse", original + "^{tree}")
        return git("rev-parse", original)
    commit = git("commit-tree", tree, "-p", "HEAD", "-m", case)
    git("update-ref", "refs/heads/" + case, commit)
    return commit


def challenge(case, file, data, original=None):
    target = row if file == "ledger" else spec / file
    revision = submission(case, target, data, original)
    record = guard = "changed " + file
    if data is None:
        record, guard = "inventory", "committed outputs"
    elif file == "step.json":
        record, guard = "working declaration", "changed input"
    elif file == "ledger":
        record = guard = "ledger format"
    if file != "ledger":
        row.unlink()
        invoke("record", case, "refused " + record)
        row.write_bytes(expected)
    invoke("record", case + "-existing", "refused " + record)
    restore()
    invoke("guard", case, "refused " + guard, revision)


def matrix(pins):
    fault = archive / "missed"
    query = (fault / "query.smt2").read_bytes()
    challenge("original-query", "query.smt2", query, "ed517e1")
    challenge("original-declaration", "step.json", (archive / "generated.json").read_bytes(), "49b1c6b")
    challenge("direct-query", "query.smt2", query)
    for name in ("query.smt2", "selected.json", "solver.out"):
        challenge("missing-" + name, name, None)
    challenge("old-plan", "selected.json", (archive / "scheduled.json").read_bytes())
    for name in ("solver.out", "receipt.json", "evidence.json", "verdict.json"):
        challenge("fault-" + name, name, (fault / name).read_bytes())
    previous = archive / "pinned/attempt.json"
    challenge("prior-attempt", "attempt.json", previous.read_bytes())
    challenge("duplicate-ledger", "ledger", expected * 2)
    assert read(previous)["plan"] == pins["plan"]
    write(current, dict(pins, revision=read(previous)["revision"]))
    row.unlink()
    invoke("record", "superseded", "refused superseded")
    row.write_bytes(expected)
    invoke("guard", "superseded", "refused superseded", clean)
    write(current, pins)


def run():
    if not __debug__:
        raise RuntimeError("assertions required")
    print(datetime.now(timezone.utc), digest(binary))
    pins = prepare()
    os.environ.update(CONTRACT=str(contract), CONTRACT_SHA=digest(contract))
    print("contract", digest(contract))
    git("config", "user.name", "SG50 fixture")
    git("config", "user.email", "sg50@example.invalid")
    git("switch", "-q", "--detach", pins["revision"])
    success()
    matrix(pins)
    git("bundle", "create", str(out / "cases.bundle"), "--branches")
    print(datetime.now(timezone.utc), "complete")


if __name__ == "__main__":
    run()
