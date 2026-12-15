"""Call the real adapter with altered inputs before it sees the clean query."""
import json
from pathlib import Path
import subprocess
import sys

assert __debug__
proof = Path(sys.argv[1])
trial = proof.parents[1]
attempt = proof.name
active = trial / "live/active.json"
start = active.read_bytes()
repo = trial / "reply"
query = proof / "query.smt2"
original = query.read_bytes()
log = trial / "out" / f"relation-{attempt}.log"


def read(name):
    return json.loads((proof / name).read_bytes())


def invoke(args):
    return subprocess.run(args, cwd=repo, capture_output=True, timeout=30, text=True)


def blocked():
    assert active.read_bytes() == start and not (proof / "relation.json").exists()
    assert not (trial / "out/contract.json").exists()
    names = {path.name for path in (trial / "live" / attempt).iterdir()}
    assert names == {"attempt.json", "start.json", "selected.json"}
    for action in ("record", "guard"):
        args = [trial / "verify", action, active, trial / "current.json", "2026-12-15"]
        if action == "guard":
            args.append("HEAD")
        result = invoke(args)
        assert result.returncode == 1 and result.stdout.startswith("refused No such file"), result
    assert not (repo / ".kiro/steps/ledger.jsonl").exists()


def refuse(label, changes, reason):
    prior = {name: (proof / name).read_bytes() for name in changes}
    try:
        for name, value in changes.items():
            data = value if isinstance(value, bytes) else json.dumps(value).encode()
            assert data != prior[name]
            (proof / name).write_bytes(data)
        result = invoke([trial / "bind", "solve", "-T:10", query])
        with log.open("a") as stream:
            print(label, result.returncode, result.stderr.strip(), file=stream)
        assert result.returncode == 1 and not result.stdout
        assert result.stderr.splitlines() == [f"concrete {attempt} {differences}", f'Error: "{reason}"']
        blocked()
        with log.open("a") as stream:
            print("no capture, record and guard refused", file=stream)
    finally:
        for name, data in prior.items():
            (proof / name).write_bytes(data)


def changed(name, arm):
    records = read(name)
    records[arm][0][0][0]["user"] = "different"
    return records


def streams():
    for side in ("base", "step"):
        refuse("prediction-" + side, {"predicted.json": changed("predicted.json", side)}, "predicted " + side)
    refuse("observation", {"observed.json": changed("observed.json", "base")}, "observed base")
    refuse("shared", {name: changed(name, "step") for name in ("observed.json", "predicted.json")},
           "observed step")
    words = read("inputs.json")
    refuse("missing", {"inputs.json": words[:-1]}, "histories")
    words[0], words[1] = words[1], words[0]
    refuse("permuted", {"inputs.json": words}, "histories")
    table = read("values.json")
    table[0], table[1] = table[1], table[0]
    refuse("value-table", {"values.json": table}, "values")


def queries():
    for name, before, after in [
        ("mapping", b"(step 0) 0", b"(step 0) 1"),
        ("bound", b"history 399", b"history 398"),
        ("predicate", b"(distinct ", b"(= "),
    ]:
        refuse(name, {"query.smt2": original.replace(before, after)}, "relation")
    if attempt == "1":
        refuse("repair-on-fault", {"query.smt2": (trial / "clean.smt2").read_bytes()}, "relation")


observed = read("observed.json")
differences = [i for i in range(399) if observed["base"][i] != observed["step"][i]]
assert len(differences) == (77 if attempt == "1" else 0)
streams()
queries()
assert query.read_bytes() == original and read("observed.json") == observed
