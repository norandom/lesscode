"""Audit the five plan controls from an extracted comparison directory."""
import hashlib
import json
from pathlib import Path
import sys

root = Path(sys.argv[1])


def read(name):
    return (root / name).read_text().strip()


def receipt(name):
    return json.loads(read(name))


def aggregate(paths, hashes):
    data = "\n".join(f"{p}\t{hashes[p]}" for p in sorted(paths))
    return hashlib.sha256(data.encode()).hexdigest()


def outcomes(run):
    return [(m["site"], m["operator"], m["sha256"], m["class"]) for m in run["mutants"]]


test = "model/tests/measure.rs"
clean = receipt("clean-inputs.json")
assert test in clean["tests"] and len(clean["tests"]) == 16
assert len(clean["sources"]) == 7
assert clean["base_tests"] == "8856298ca961a298e74bb866ce03261bd8dca52b1dcf7502cad5f86d15999c1f"
assert "13 tests run: 13 passed" in read("schedule-tests.log")
baseline = receipt("clean.json")
control = receipt("clean-run.json")
assert control["counts_by_class"] == {"killed": 10, "survived": 17}
for arm, status in [("clean", ""), ("unrelated", "M trial-note.txt")]:
    inputs = receipt(f"{arm}-inputs.json")
    assert read(f"{arm}.status") == status
    diff = read(f"{arm}.diff").splitlines()
    edits = [line for line in diff if line.startswith(("+", "-")) and not line.startswith(("+++", "---"))]
    expected_edits = {"clean": [], "unrelated": ["+edited"]}
    assert edits == expected_edits[arm]
    for key in ["tests", "sources", "base", "blobs", "base_tests"]:
        assert inputs[key] == clean[key]
    changed = {p for p, h in inputs["working"].items() if h != inputs["base"][p]}
    assert not changed
    assert inputs["base_tests"] == aggregate(inputs["tests"], inputs["base"])
    assert inputs["working_tests"] == aggregate(inputs["tests"], inputs["working"])
    assert read(f"{arm}.exit") == "0"
    plan = receipt(f"{arm}.json")
    run = receipt(f"{arm}-run.json")
    assert not plan["incomplete"] and not run["incomplete"] and not run["void"]
    assert plan["run"] == f"/trial/work-{arm}/plan-run.json"
    assert plan["smt"]["required"] and plan["smt"]["base"] == read("base")
    assert plan["smt"]["scope"] == {p: inputs["blobs"][p] for p in inputs["sources"]}
    assert plan["smt"] == baseline["smt"] and plan["functions"] == baseline["functions"]
    assert run["test_files_sha256"] == inputs["working_tests"]
    assert run["test_files_sha256"] == inputs["base_tests"]
    for key in ["source_files_sha256", "pack_sha256", "config_sha256", "counts_by_class"]:
        assert run[key] == control[key]
    assert len(run["source_files_sha256"]) == 3
    assert all(inputs["base"][p] == h for p, h in run["source_files_sha256"].items())
    assert outcomes(run) == outcomes(control)
for arm, code, path in [("edited", "M", test), ("added", "??", "model/tests/preflight_added.rs"),
                        ("deleted", "D", test)]:
    assert read(f"{arm}.status") == f"{code} {path}"
    assert read(f"{arm}.exit") == "3"
    assert f"dirty selected test: {path} differs from {read('base')}" in read(f"{arm}.log")
    assert read(f"{arm}.work") == "absent"
    assert not (root / f"{arm}.json").exists()
    assert not (root / f"{arm}-run.json").exists()
print("Three selected test changes refused before mutation work. Both controls passed.")
