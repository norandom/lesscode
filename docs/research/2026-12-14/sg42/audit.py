"""Offline publication audit in addition to the SG39 decision and Git audit."""
import hashlib
import json
from pathlib import Path
import sys

assert __debug__
folder = Path(sys.argv[1])
r = folder / "sg39"
e = folder / "sg42"


def read(path):
    return json.loads(path.read_bytes())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def validate_attempt(path):
    start = read(path / "start.json")
    bundle = path / "bundle"
    verdict = read(bundle / "verdict.json")
    manifest = read(bundle / "manifest.json")
    files = manifest.pop("files")
    assert manifest == start
    assert set(files) == set(read(e / "request.json")["files"]) - {"verdict.json"}
    for name, pair in files.items():
        data = (bundle / name).read_bytes()
        assert pair == [len(data), digest(data)]
    for name in ("receipt.json", "evidence.json"):
        assert read(bundle / name)["attempt"] == start["attempt"]
    assert verdict["binding"] == dict(start, manifest=digest((bundle / "manifest.json").read_bytes()))


for attempt in [r / "first", r / "selected", e / "older"]:
    validate_attempt(attempt)
outcome = read(e / "outcomes.json")
attempts = [r / name for name in ("first", "selected", "retry")]
attempts += [e / name for name in ("older", "newer", "invalid")]
ids = [read(path / "start.json")["attempt"] for path in attempts]
assert len(set(ids)) == 6 and ids == outcome["attempts"]
assert outcome["older"] == "unpublished: superseded" and outcome["newer"] == -15
assert outcome["pair"] == ["refused incomplete check"] * 2
assert read(e / "pending.json") == read(e / "newer/start.json")
assert all(not (path / "end.json").exists() for path in attempts[3:])
assert all(not (path / "bundle").exists() for path in attempts[4:])
assert "Refused: solver" in (e / "invalid.log").read_text()
assert (e / "invalid/raw/solver.out").read_bytes() == b"sat\n"
assert "Matched 16 pairs" in (e / "matrix.log").read_text()
assert (e / "calendar.log").read_text().splitlines() == [
    "record day 2026-12-15 exit 0 unchanged",
    "guard day 2026-12-15 exit 0 accepted",
    "record day 2026-12-15 exit 1 refused ledger format"]
print("Verified six starts, interrupted selection, supersession, validation failure and prior controls.")
