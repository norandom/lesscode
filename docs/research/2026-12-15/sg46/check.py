"""Score a generated plan against the historical declaration and original edits."""
from pathlib import Path
import json
import shutil
import subprocess as sp
from datetime import datetime, timezone

assert __debug__
trial = Path("/trial")
repo = trial / "reply"
results = trial / "results"
spec = Path(".kiro/specs/replies")
proofs = trial / "proofs"


def read(path):
    return json.loads(path.read_bytes())


def git(*args):
    return sp.check_output(["git", *args], cwd=repo, text=True, timeout=30).strip()


def preflight():
    old, plan = [read(folder / "plan.json") for folder in (trial, results)]
    assert plan["receipt"] == "step-plan-v1" and plan["incomplete"] is False
    key = lambda row: (row["file"], row["function"])
    assert sorted(old["functions"], key=key) == sorted(plan["functions"], key=key)
    seed, = [f for f in plan["functions"] if f["function"] == "with_repairs"]
    assert (seed["noticed"], seed["unnoticed"]) == (10, 1)
    cfg, decl = read(results / "config.json"), read(trial / "step.json")
    assert sorted(decl["scope"]) == sorted(cfg["files"])
    assert all(cfg[k] == decl[k] for k in ("test_paths", "test"))
    assert all(cfg[k] == v for k, v in decl["run"].items())
    assert (results / "base").read_text().strip() == git("rev-parse", "main")
    print("Matched plan rows and declaration scope, tests and run settings.", flush=True)


def proof(folder, case, rev):
    rcpt = read(folder / "receipt.json")
    assert rcpt["base"] == (results / "base").read_text().strip() and rcpt["revision"] == rev
    assert rcpt["cases"] == 399 and rcpt["prediction_errors"] == {"base": 0, "step": 0}
    assert read(folder / "observed.json") == read(folder / "predicted.json")
    if case == "missed":
        assert rcpt["solver"] == "sat" and not rcpt["passed"]
        assert rcpt["differences"] == 77 and rcpt["minimal"]["word"] == [6, 0]
    else:
        assert rcpt["solver"] == "unsat" and rcpt["passed"] and rcpt["differences"] == 0


def check(case, rev, expected):
    folder = results / case
    folder.mkdir()
    if case == "missed":
        git("switch", "-qc", "step/replies", rev)
    else:
        git("merge", "--ff-only", rev)
    assert git("rev-parse", "HEAD") == rev and not git("status", "--porcelain")
    assert (repo / spec / "step.json").read_bytes() == (trial / "step.json").read_bytes()
    print(datetime.now(timezone.utc), case, rev, flush=True)
    before = set(proofs.iterdir())
    cmd = ["core", "step", "check", "--repo", repo, "--declaration", spec / "step.json",
           "--work", trial / ("check-" + case)]
    with (folder / "check.log").open("wb") as stream:
        status = sp.run(cmd, cwd=repo, stdout=stream, stderr=sp.STDOUT, timeout=900).returncode
    created = set(proofs.iterdir()) - before
    for name in ("verdict.json", "evidence.json"):
        path = repo / spec / name
        if path.exists():
            shutil.move(path, folder / name)
    if created:
        source, = created
        for path in source.iterdir():
            if path.suffix in (".json", ".smt2", ".out"):
                shutil.copy(path, folder)
    score(case, rev, expected, status, bool(created))


def score(case, rev, expected, status, created):
    folder = results / case
    verdict = read(folder / "verdict.json")
    assert verdict["revision"] == rev and verdict["base"] == (results / "base").read_text().strip()
    scores = {c["name"]: c["result"] for c in verdict["checks"]}
    print(datetime.now(timezone.utc), verdict["result"], scores, flush=True)
    assert status == int(expected is not None)
    assert verdict["result"] == ("refused" if expected else "accepted")
    assert [k for k, val in scores.items() if val != "pass"] == ([expected] if expected else [])
    if case == "pinned":
        assert not created and "exit Some(100)" in str(verdict["reasons"])
        return
    assert scores["tests and fault runs"] == scores["planted faults"] == "pass"
    assert created
    proof(folder, case, rev)


if __name__ == "__main__":
    preflight()
    check("missed", "db09747ce1ef307c416f52e1978ca5d090648aa3", "evidence for criteria")
    check("pinned", "f0436917f882a4259b22700e945b78c8e30465ee", "tests and fault runs")
    check("repair", "0b4af29588fecbe69fb5014fe2e8c9ffc814a653", None)
