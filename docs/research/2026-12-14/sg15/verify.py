"""Verify the R246 comparison from an unpacked receipt directory."""
import hashlib
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])
helper = "model/src/measure.rs"


def read(name):
    return (root / name).read_text().strip()


def receipt(name):
    return json.loads(read(name))


base = read("base")
plans = {}
runs = {}
for arm in ("clean", "dirty"):
    assert read(f"{arm}.exit") == "0"
    plan = plans[arm] = receipt(f"{arm}.json")
    run = runs[arm] = receipt(f"{arm}-run.json")
    assert plan["run"] == f"/trial/work-{arm}/plan-run.json"
    assert not plan["incomplete"] and not run["incomplete"]
    assert plan["smt"]["required"] and plan["smt"]["base"] == base
    digest, path = read(f"{arm}.sha256").split()
    assert path == helper and run["source_files_sha256"][helper] == digest
    assert len(plan["smt"]["scope"]) == 7
    recorded = set(run["source_files_sha256"])
    assert recorded == {"model/src/guard_run.rs", "model/src/main.rs", helper}
    assert recorded <= set(plan["smt"]["scope"])
    data = (root / f"{arm}-measure.rs").read_bytes()
    assert hashlib.sha256(data).hexdigest() == digest
    header = f"blob {len(data)}\0".encode()
    assert hashlib.sha1(header + data).hexdigest() == read(f"{arm}.blob")
    print(arm, "mutation source", digest, "counts", run["counts_by_class"])

assert not read("clean.diff")
assert [line for line in read("dirty.diff").splitlines()
        if line.startswith(("+", "-")) and not line.startswith(("+++", "---"))] == [
            "+// Source identity control."
        ]
assert plans["clean"]["smt"] == plans["dirty"]["smt"]
assert plans["dirty"]["smt"]["scope"][helper] == read("clean.blob")
assert read("dirty.blob") != read("clean.blob")
sources = runs["clean"]["source_files_sha256"]
assert [p for p in sources if sources[p] != runs["dirty"]["source_files_sha256"][p]] == [helper]
for key in ("config_sha256", "test_files_sha256", "pack_sha256"):
    assert runs["clean"][key] == runs["dirty"][key]
print("Both plans complete. Same committed classification. Only measure.rs changed in mutation inputs.")
