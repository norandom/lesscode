"""Offline cross-check of SG39 logs, selected bytes and committed challenge trees."""
import hashlib
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile

assert __debug__, "run without -O"
root = Path(sys.argv[1]).resolve()
spec = ".kiro/specs/replies/"
ledger = ".kiro/steps/ledger.jsonl"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads((root / path).read_bytes())


def check_attempt(name):
    folder = root / name
    start = read(folder / "start.json")
    end = read(folder / "end.json")
    assert set(start) == {"attempt", "revision", "base", "plan", "declaration"}
    assert sha((folder / "step.json").read_bytes()) == start["declaration"]
    assert sha((root / "plan.json").read_bytes()) == start["plan"]
    verdict = read(folder / "verdict.json")
    assert verdict["revision"] == start["revision"] and verdict["base"] == start["base"]
    if name == "retry":
        assert start == end and not (folder / "bundle").exists()
        assert (folder / "status").read_text() == "1"
        assert verdict["result"] == "refused" and "reply-effects" in verdict["reasons"][0]
        return start
    assert (folder / "status").read_text() == "0" and verdict["result"] == "accepted"
    bundle = folder / "bundle"
    proof = read(bundle / "manifest.json")
    files = proof.pop("files")
    assert proof == start
    assert set(files) == set(("base.ir.json step.ir.json evidence.json inputs.json observed.json "
                              "predicted.json query.smt2 receipt.json solver.out values.json "
                              "baseline.jsonl tools.sha256").split())
    for filename, pair in files.items():
        data = (bundle / filename).read_bytes()
        assert pair == [len(data), sha(data)]
    bound = read(bundle / "verdict.json")
    binding = bound.pop("binding")
    assert bound == verdict and binding == dict(start, manifest=sha((bundle / "manifest.json").read_bytes()))
    assert end == dict(binding, verdict=sha((bundle / "verdict.json").read_bytes()))
    check_observations(bundle, start)
    return start


def check_observations(folder, start):
    receipt = read(folder / "receipt.json")
    evidence = read(folder / "evidence.json")
    for item in (receipt, evidence):
        assert all(item[k] == start[k] for k in ("attempt", "base", "revision"))
    criterion, = evidence["criteria"]
    assert criterion["passed"] and criterion["id"] == "reply-effects"
    assert receipt["passed"] and receipt["solver"] == "unsat"
    assert (folder / "solver.out").read_bytes() == b"unsat\n"
    actual = read(folder / "observed.json")
    repeat = list(map(json.loads, (folder / "baseline.jsonl").read_bytes().splitlines()))
    assert actual == read(folder / "predicted.json")
    assert actual["base"] == actual["step"] == repeat
    assert len(repeat) == len(read(folder / "inputs.json")) == 399


def audit_trees(repo):
    def git(*args):
        return sp.check_output(["git", *args], cwd=repo)

    rows = {name: read(name + ".json") for name in
            ("control missing altered missing-query altered-answer previous missing-verdict "
             "moved-source moved-base mode manifest receipt verdict conflict no-selection failed-retry").split()}
    control = rows["control"]
    assert control["record"] == "appended" and control["guard"] == "accepted"
    line = (root / "control.ledger").read_bytes()
    assert control["before"] is None and control["after"] == sha(line)
    assert json.loads(line)["verdict_sha256"] == read("selected/end.json")["verdict"]
    for name, row in rows.items():
        assert git("rev-parse", "trials/" + name).decode().strip() == row["commit"]
        assert git("show", row["commit"] + ":" + ledger) == line * (2 if name == "conflict" else 1)
        if name != "control":
            assert row["before"] == row["after"]
            assert row["record"].startswith("refused") and row["guard"].startswith("refused")
    check_selected_trees(git, rows)


def check_selected_trees(git, rows):
    for name in ("control", "previous", "failed-retry"):
        folder = root / ("first" if name == "previous" else "selected") / "bundle"
        for path in folder.iterdir():
            assert git("show", rows[name]["commit"] + ":" + spec + path.name) == path.read_bytes()
    assert rows["failed-retry"]["guard"] == rows["failed-retry"]["record"] == "refused incomplete check"
    guards = read("guards.json")
    assert set(guards) == {"empty", "merge", "extra-file", "no-ledger", "input-change"}
    for name, row in guards.items():
        assert row["guard"].startswith("refused")
        assert git("rev-parse", "trials/" + name).decode().strip() == row["commit"]


starts = [check_attempt(name) for name in ("first", "selected", "retry")]
assert len({s.pop("attempt") for s in starts}) == 3 and starts[0] == starts[1] == starts[2]
assert read("first/verdict.json") == read("selected/verdict.json")
assert len(read("probes.json")) == 6 and all(v.startswith("refused") for v in read("probes.json").values())
with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
    sp.run(["git", "clone", "-q", "--mirror", root / "trials.bundle", tmp], check=True)
    audit_trees(tmp)
print("Verified three attempts, 16 paired outcomes, six check probes and five tree controls.")
