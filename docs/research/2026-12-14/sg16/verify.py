"""Audit the archived source-selection controls. Run with the extracted directory."""
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])


def read(name):
    return (root / name).read_text().strip()


def receipt(name):
    return json.loads(read(name))


base = read("base")
selected = receipt("selected.json")
assert len(selected) == 7
assert read("clean.paths") == read("clean.diff") == ""
assert read("unrelated.paths") == "trial-note.txt"
assert read("dirty.paths") == "model/src/measure.rs"
assert "trial-note.txt" not in selected
assert "+// Source identity control." in read("dirty.diff")
assert "+edited" in read("unrelated.diff")
assert int(read("dirty.exit")) != 0
assert f"dirty planning input: model/src/measure.rs differs from {base}" in read("dirty.log")
assert read("dirty.outputs") == "no plan or mutation work directory"
assert not (root / "dirty.json").exists()
assert not (root / "dirty-run.json").exists()

plans = []
runs = []
for arm in ("clean", "unrelated"):
    assert read(f"{arm}.exit") == "0"
    plan = receipt(f"{arm}.json")
    run = receipt(f"{arm}-run.json")
    assert plan["run"] == f"/trial/work-{arm}/plan-run.json"
    assert plan["smt"]["required"] and plan["smt"]["base"] == base
    assert plan["smt"]["scope"] == {p: v["blob"] for p, v in selected.items()}
    assert not plan["incomplete"] and not run["incomplete"]
    digests = run["source_files_sha256"]
    assert set(digests) == {"model/src/guard_run.rs", "model/src/main.rs", "model/src/measure.rs"}
    assert all(selected[p]["sha256"] == digest for p, digest in digests.items())
    plans.append(plan)
    runs.append(run)

for key in ("functions", "smt"):
    assert plans[0][key] == plans[1][key]
for key in ("source_files_sha256", "test_files_sha256", "config_sha256", "pack_sha256", "counts_by_class"):
    assert runs[0][key] == runs[1][key]
def outcomes(run):
    return [(row["site"], row["operator"], row["sha256"], row["class"])
            for row in run["mutants"]]


assert outcomes(runs[0]) == outcomes(runs[1])
assert runs[0]["counts_by_class"] == {"killed": 10, "survived": 17}
assert "13 tests run: 13 passed" in read("schedule-tests.log")
print("Clean and unrelated plans match across 7 committed blobs and 3 mutation source hashes.")
print("Dirty helper refused by path before plan or mutation work. Native regressions: 13/13.")
