"""Run the R249 acceptance checks and verify the snapshot control."""
import json
from pathlib import Path
import subprocess
import sys
import tarfile

root = Path(sys.argv[1])
prior = Path(__file__).resolve().parents[1] / "sg18" / "verify.py"
subprocess.run([sys.executable, prior, root], check=True)


def read(name):
    return (root / name).read_text().strip()


def receipt(name):
    return json.loads(read(name))


test = "model/tests/measure.rs"
assert read("late.exit") == "0"
assert read("late.status") == f"M {test}"
assert '+compile_error!("SG19 live checkout control");' in read("late.diff")
assert int(read("live-build.exit")) not in (0, 124)
assert "error: SG19 live checkout control" in read("live-build.log")
inputs = receipt("late-inputs.json")
assert inputs["working_tests"] != inputs["base_tests"]
assert {p for p, h in inputs["working"].items() if inputs["base"][p] != h} == {test}
tree = receipt("clean-tree.json")
assert tree["base"] == read("base") and tree["files"][test] == inputs["blobs"][test]
assert receipt("late-tree.json") == receipt("unrelated-tree.json") == tree
plan = receipt("late.json")
clean = receipt("clean.json")
assert not plan["incomplete"] and plan["run"] == "/trial/work-late/plan-run.json"
assert plan["smt"] == clean["smt"] and plan["functions"] == clean["functions"]
r = receipt("late-run.json")
control = receipt("clean-run.json")
assert not r["incomplete"] and not r["void"]
assert r["test_files_sha256"] == control["test_files_sha256"] == inputs["base_tests"]
for key in ("source_files_sha256", "counts_by_class", "pack_sha256", "config_sha256"):
    assert r[key] == control[key]
for a,b in zip(control["mutants"], r["mutants"], strict=True):
    assert all(a[k] == b[k] for k in ("site", "operator", "sha256", "class"))
print(f"Verified the committed bytes of {len(tree['files'])} files in all three plan snapshots.")
print("The live test failed to build while the snapshot plan reproduced the clean result.")


# Each disposable specimen has its own commit timestamp and hence its own base ID.
def clean_signature(plan, run):
    classification = dict(plan["smt"])
    del classification["base"]
    fields = ("site", "operator", "sha256", "class")
    return (classification, plan["functions"], run["test_files_sha256"],
            run["source_files_sha256"], run["counts_by_class"],
            [tuple(row[k] for k in fields) for row in run["mutants"]])


day = Path(__file__).resolve().parents[1]
for folder in ("sg16", "sg17", "sg18"):
    with tarfile.open(day / folder / "receipts.tar.xz") as archive:
        plan_file = archive.extractfile("comparison/clean.json")
        run_file = archive.extractfile("comparison/clean-run.json")
        assert clean_signature(json.load(plan_file), json.load(run_file)) == clean_signature(clean, control)
print("Clean classification, function rows, digests and mutation outcomes matched R247 through R250.")
