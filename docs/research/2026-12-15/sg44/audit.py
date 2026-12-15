"""Audit the scope of the SG44 claims, excluding the legacy calendar run."""
from pathlib import Path
import json
import sys
import subprocess as sp

root = Path(sys.argv[1]).resolve()
assert __debug__


def cases(target, policy):
    names = set(policy["files"]) | {"manifest.json"}
    assert len(names) == (14 if target == "reply" else 13)
    adverse = {"extra", "duplicate", "foreign plan", "swapped contract",
               "wrong target", "previous complete bundle"}
    adverse.update({"pending.json", "invalid/start.json", "retry"} if target == "reply"
                   else {"positive", "stale", "fault"})
    return adverse | {op + name for name in names for op in ("omit ", "replace ")}


def verify(label, target, decisions):
    here = root / label
    policy = json.loads((here / (target + ".json")).read_bytes())
    rows = [r for r in decisions if r["target"] == target]
    expected = cases(target, policy)
    assert len(rows) == len(expected) + 1
    assert {r["case"] for r in rows} == expected | {"clean"}
    for row in rows:
        if row["case"] == "clean":
            assert (row["record"], row["guard"]) == ("appended", "accepted")
        else:
            assert all(row[k].startswith("refused ") for k in ("record", "guard"))
    bundle = here / (target + ".bundle")
    cmd = ["git", "bundle", "list-heads", str(bundle)]
    refs = sp.check_output(cmd, text=True).splitlines()
    assert {line.split()[0] for line in refs} == {row["commit"] for row in rows}
    ledger = json.loads((here / (target + ".ledger")).read_bytes())
    assert ledger["previous"] == ""
    if target == "csv":
        assert ledger["kind"] == "evidence-only"
        ledger = ledger["selection"]
    assert ledger["revision"] == policy["pins"]["revision"]
    print(label, target, len(expected), "refusals per boundary and one clean pair")


for name in ["archived", "fresh"]:
    data = (root / name / "decisions.jsonl").read_text().splitlines()
    assert len(data) == 74
    for key in ["reply", "csv"]:
        verify(name, key, list(map(json.loads, data)))
assert "Matched 16 pairs" in (root / "regression.log").read_text()
assert "debug/verify" in (root / "matrix44.py").read_text()
assert "debug/lifecycle" in (root / "calendar44.sh").read_text()
print("SG41 matrix matched. Calendar excluded, legacy executable.")
