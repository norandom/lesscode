"""Recompute the query from the retained MIR and test moving only the base ref."""
import hashlib
import json
from pathlib import Path
import subprocess as sp
from compare import compare
from vectors import extract
from writers import joined

root=Path("/trial")
repo=root/"src"
out=root/"results/sg35"
def read(path):
    return json.loads(path.read_text())
def sha(data):
    return hashlib.sha256(data).hexdigest()
for name in ("accepted","wrong-slot"):
    path=out/name
    receipt=read(path/"receipt.json")
    for side in ("base","step"):
        assert sha((path/(side+".mir")).read_bytes())==receipt["mir"][side]["slice"]
        for file,digest in receipt["sources"][side].items():
            revision=receipt["base" if side=="base" else "revision"]
            assert sha(sp.check_output(["git","show",revision+":"+file],cwd=repo))==digest
            assert sha((path/side/file).read_bytes())==digest
    baseline=extract((path/"base.mir").read_text(),(root/"control.mir").read_text())
    candidate=joined((path/"step.mir").read_text())
    query=compare(baseline,candidate).encode()
    assert query==(path/"grouping.smt2").read_bytes() and sha(query)==receipt["query_sha256"]
    assert sp.check_output([root/"solver/usr/bin/z3","-T:10",path/"grouping.smt2"],text=True).strip()==receipt["answer"]

clone=root/"base-guard-control"
record=sp.check_output(["git","log","--all","--format=%H","--grep=^record accepted revision$"],cwd=repo,text=True).strip()
assert len(record)==40
sp.run(["git","clone","-q","--no-local",repo,clone],check=True)
sp.run(["git","branch","main","origin/main"],cwd=clone,check=True)
guard=["core","step","guard","--repo",clone,"--branch","step/streams","--revision",record]
def guard_log(name,want):
    with (out/(name+".log")).open("wb") as fd:
        assert sp.run(guard,cwd=clone,stdout=fd,stderr=sp.STDOUT).returncode==want
guard_log("fresh-record",0)
# The alternate base is a real commit with a changed closure. The recorded
# candidate and its verdict remain at exactly the same revision in both calls.
sp.run(["git","branch","-f","main","origin/closure-base"],cwd=clone,check=True)
guard_log("moved-base",1)
assert "base is another commit" in (out/"moved-base.log").read_text()
assert "changed after" in (out/"stale-guard.log").read_text()
assert read(out/"accepted.verdict.json")["revision"]==read(out/"ledger.jsonl")["revision"]
print("Verified both archived queries, revision blobs, ledger, fresh guard and changed-base refusal.")
# Change just a disposable pinned input and invoke the recorded command.
# Restore its exact bytes after the control so the reproducible bundle is intact.
pin=root/"trusted.json"
saved=pin.read_bytes()
try:
    pin.write_bytes(saved+b"\n")
    command=read(out/"step.json")["criteria"][0]["command"]
    with (out/"changed-criterion-input.log").open("w") as log:
        proc=sp.run(command,cwd=repo,stdout=log,stderr=sp.STDOUT)
        assert proc.returncode==1
        print("Declared input digest mismatch: exit 1",file=log)
finally:
    pin.write_bytes(saved)
sp.run(["git","bundle","create",out/"specimen.bundle","--all"],cwd=repo,check=True)
sp.run(["git","bundle","verify",out/"specimen.bundle"],cwd=repo,check=True)
