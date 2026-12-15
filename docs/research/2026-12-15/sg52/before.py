"""Faults at the real native return, before the Rust adapter can complete."""
import json
from pathlib import Path
import subprocess
import sys

assert __debug__
root = Path("/trial")
active = root / "live/active.json"
folder = root / "live" / sys.argv[1]
proof = root / "proofs" / sys.argv[1]
spec = root / "reply/.kiro/specs/replies"
verdict = spec / "verdict.json"
contract = root / "out/contract.json"
pending = active.read_bytes()
original = verdict.read_bytes()


def replace(changes):
    for path, data in changes.items():
        if data is None:
            path.unlink()
        else:
            path.write_bytes(data)


def refuse(label, changes, reason):
    prior = {p: p.read_bytes() if p.exists() else None for p in changes}
    assert changes != prior and not contract.exists()
    try:
        replace(changes)
        run = subprocess.run(["/trial/bind", "complete"], capture_output=True, timeout=30)
        print(label, run.returncode, run.stderr.decode().strip())
        assert run.returncode == 1 and run.stderr == f'Error: "{reason}"\n'.encode()
        assert active.read_bytes() == pending and verdict.read_bytes() == original
        assert not contract.exists() and not (folder / "end.json").exists()
        assert not (root / "reply/.kiro/steps/ledger.jsonl").exists()
    finally:
        replace(prior)


def pair(number):
    stem = str(number)
    query = folder / (stem + ".smt2")
    answer = folder / (stem + ".out")
    other = root / "live/1" / ("2" if stem == "1" else "1")
    refuse("omit-" + stem, {query: None, answer: None}, "missing call file")
    refuse("swap-" + stem, {query: other.with_suffix(".smt2").read_bytes(),
                            answer: other.with_suffix(".out").read_bytes()}, "changed input")
    refuse("result-" + stem, {answer: b"unknown\n"}, "changed result")


def replay():
    path = proof / "receipt.json"
    data = json.loads(path.read_bytes())
    witness = data.pop("solver_witness")
    refuse("omit-replay", {path: json.dumps(data).encode()}, "missing replay")
    data["solver_witness"] = dict(witness, step=witness["base"])
    refuse("alter-replay", {path: json.dumps(data).encode()}, "replay mismatch")


def probe():
    state = json.loads(pending)
    assert str(state["id"]) == folder.name and "files" not in state
    print("pending", state["id"], state["revision"], state["exit"])
    refuse("extra-call", {folder / "3.out": b"sat\n"}, "extra call file")
    evidence = spec / "evidence.json"
    if folder.name == "2":
        refuse("pinned-evidence", {evidence: b"{}"}, "unexpected evidence")
        return
    pair(1)
    if folder.name == "1":
        pair(2)
        replay()
    data = json.loads(evidence.read_bytes())
    data["criteria"][0]["command"] = ["/bin/true"]
    refuse("criterion", {evidence: json.dumps(data).encode()}, "criterion")


probe()
