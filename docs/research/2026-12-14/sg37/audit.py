"""Verify retained evidence against the archived Git objects and prior trial."""
import hashlib
import json
from pathlib import Path
import re
import subprocess as sp
import sys
import tarfile
import tempfile

root = Path(sys.argv[1]).resolve()
prior = Path(__file__).resolve().parents[1] / "sg36/receipts.tar.xz"
with tarfile.open(prior) as archive:
    old = json.load(archive.extractfile("sg36/clear-findings.ordinary.verdict.json"))
    sources = json.load(archive.extractfile("sg36/results.json"))

def read(name):
    return json.loads((root / name).read_bytes())

def normalized(path):
    return re.sub(r"^ +debug [A-Za-z0-9_]+ => _[0-9]+;\n", "", path.read_text(), flags=re.M)

bad = read("clear-findings.verdict.json")
clean = read("clean.verdict.json")
assert old["result"] == clean["result"] == "accepted" and bad["result"] == "refused"
assert old["hashes"]["scope"] == bad["hashes"]["scope"]
assert old["hashes"]["tests"] == bad["hashes"]["tests"] == clean["hashes"]["tests"]
assert old["base"] == bad["base"] == clean["base"]
assert bad["checks"][-1]["name"] == "evidence for criteria" and bad["checks"][-1]["result"] == "refused"
assert all(row["result"]=="pass" for row in bad["checks"][:-1] + clean["checks"])
assert clean["size"]["tokens"] == [1222,1109]
assert "accepted" in (root/"guard.log").read_text()
assert "recorded as accepted" in (root/"record.log").read_text()

with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
    sp.run(["git","clone","-q",root/"specimen.bundle",tmp],check=True)
    for case in ("clear-findings","omit-key","third-event","wrong-slot","clean","renamed","reordered"):
        folder = root / case
        receipt = read(case+"/receipt.json")
        source = sp.check_output(["git","show",receipt["revision"]+":src/stream_monitor.rs"],cwd=tmp)
        assert hashlib.sha256(source).hexdigest() == receipt["source"]
        if case in sources:
            assert receipt["source"] == sources[case]["source"]
            assert receipt["panel_differences"] == sources[case]["differences"]
        if case in ("clean","clear-findings"):
            assert receipt["revision"] == read(case+".verdict.json")["revision"]
        matches = normalized(folder/"step.mir") == normalized(folder/"reconstructed.mir")
        assert matches == receipt["frame_matches"] == (case in ("clean","renamed","reordered","wrong-slot"))
        assert (folder/"grouping.smt2").is_file() == matches
        if matches:
            assert receipt["answer"] == ("sat" if case=="wrong-slot" else "unsat")
        if case == "third-event":
            assert receipt["panel_differences"] == 0 and receipt["third_event_differs"]
        assert receipt["passed"] == (case in ("clean","renamed","reordered"))
        if not receipt["passed"]:
            assert receipt["expected"] != receipt["actual"]
print("Verified same base, tests and faulty source, revised verdicts, seven compiler comparisons and repair.")
