"""Audit the archived adoption verdicts against their source blobs and public witness."""
import hashlib
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile

root=Path(sys.argv[1]).resolve()
def read(name):
    return json.loads((root/name).read_bytes())
def sha(data):
    return hashlib.sha256(data).hexdigest()
rows=read("results.json")
assert [rows[n]["differences"] for n in ("clean","renamed","omit-key","clear-findings")]==[0,0,56,314]
assert rows["omit-key"]["expected"]==rows["clear-findings"]["expected"]
assert rows["omit-key"]["actual"]==rows["clear-findings"]["actual"]==[]
with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
    sp.run(["git","clone","-q",root/"specimen.bundle",tmp],check=True)
    for name,row in rows.items():
        p=read(name+".direct.receipt.json")
        source=sp.check_output(["git","show",p["revision"]+":src/stream_monitor.rs"],cwd=tmp)
        assert sha(source)==row["source"]==p["sources"]["step"]["src/stream_monitor.rs"]
        assert p["answer"]=="unsat" and p["passed"]
        assert (root/(name+".direct.smt2")).read_bytes()==(root/"clean.direct.smt2").read_bytes()
        assert sha((root/(name+".direct.smt2")).read_bytes())==p["query_sha256"]
    bad=read("clear-findings.ordinary.verdict.json")
    protected=read("protected-bad.verdict.json")
    for v in (bad,protected):
        source=sp.check_output(["git","show",v["revision"]+":src/stream_monitor.rs"],cwd=tmp)
        assert sha(source)==rows["clear-findings"]["source"]
    assert bad["result"]=="accepted" and len(bad["checks"])==8 and all(c["result"]=="pass" for c in bad["checks"])
    assert protected["result"]=="refused" and any(c["name"]=="tests and fault runs" and c["result"]=="refused" for c in protected["checks"])
    fixed=read("protected-repair.verdict.json")
    assert fixed["result"]=="accepted" and fixed["size"]["tokens"]==[1222,1109]
    assert "accepted" in (root/"repair-guard.log").read_text()
print("Verified reproducer revisions, four identical queries, released false acceptance, refusal and repair.")
