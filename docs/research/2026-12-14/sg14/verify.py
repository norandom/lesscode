"""Verify retained SG14 plans, verdicts and native receipts in an unpacked archive."""
import hashlib
import itertools
import json
from pathlib import Path


def load(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


for layout in ("original", "renamed", "private"):
    directory = Path("results", layout)
    base = (directory / "base").read_text().strip()
    tip = (directory / "tip").read_text().strip()
    plan = load(directory / "plan.json")
    verdict = load(directory / "verdict.json")
    proof = verdict["smt"]
    assert plan["smt"]["required"] and not plan["incomplete"]
    assert set(plan["smt"]["scope"]) == set(verdict["hashes"]["scope"])
    assert plan["smt"]["base"] == base == proof["base"]
    assert proof["revision"] == tip == verdict["revision"]
    assert proof["plan_sha256"] == digest(directory / "plan.json")
    assert verdict["result"] == "accepted" and len(proof["receipts"]) == 6
    assert {row["name"] for row in verdict["checks"] if row["result"] == "pass"} >= {
        "SMT", "tests and fault runs", "planted faults"}
    count = 0
    for length in range(6):
        evidence = Path("proofs", tip)
        run = evidence / f"run{length}"
        result = load(run / "result.json")
        assert result["target_sha256"] == digest(evidence / f"n{length}.json")
        assert result["solver"]["sha256"] == plan["smt"]["solver"]
        pair, = result["comparisons"]
        assert pair["solver"] == "unsat" and pair["verdict"] == "same"
        assert pair["difference_ids"] == pair["unexplained_ids"] == []
        left, right = [load(run / f"all-{side}.json")["reports"] for side in ("base","edit")]
        assert left == right and len(left) == result["cases"] == 4**length
        words = sorted(row["word"] for row in left)
        assert words == ["".join(w) for w in itertools.product("0123", repeat=length)]
        names = ("result.json", "compare-base-edit.smt2", "compare-base-edit.txt",
                 "census.smt2", "census.txt", "all-base.json", "all-edit.json")
        combined = "".join(digest(run / name) for name in names).encode()
        assert hashlib.sha256(combined).hexdigest() == proof["receipts"][length]
        count += len(left)
    assert count == 1365
    print(layout, base, tip, count)

for length in range(6):
    records = list(Path("proofs").glob(f"*/run{length}/all-base.json"))
    assert len(records) == 3 and len({digest(path) for path in records}) == 1

private = Path("results/private")
bad = load(private / "write-verdict.json")
assert bad["revision"] == (private / "bad-tip").read_text().strip()
assert any(row["name"] == "planted faults" and row["result"] == "refused" for row in bad["checks"])
first_path = Path("first-batch/private/write-verdict.json")
if first_path.is_file():
    first = load(first_path)
    assert first["result"] == "refused" and all(row["name"] != "SMT" for row in first["checks"])
assert bad["base"] == (private / "base").read_text().strip()
assert bad["result"] == "refused" and "smt" not in bad
assert any(row["name"] == "SMT" and row["result"] != "pass" for row in bad["checks"])
assert "unsupported measurement transition or TrialCounts::add write" in (private / "write.log").read_text()
assert "Outcome and with_repairs" in (private / "missing-helper.log").read_text()
for layout in ("original", "renamed", "private"):
    assert "/trial/z3/usr/bin/z3" in Path("results",layout,"preflight.log").read_text()
print("Missing dependency, missing solver and unsupported edit verified.")
