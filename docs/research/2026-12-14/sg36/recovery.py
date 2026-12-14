"""Recheck the false acceptance with the captured public witness pinned first."""
import json
from pathlib import Path
import shutil
import subprocess as sp

root=Path("/trial")
repo=root/"src"
out=root/"results/sg36"
spec=Path(".kiro/specs/streams")
module=Path("src/stream_monitor.rs")
def git(*args):
    return sp.check_output(["git",*args],cwd=repo)
def commit(message,*files):
    git("add","--",*files)
    git("commit","-qm",message)
def run(name,args,want):
    with (out/(name+".log")).open("wb") as fd:
        proc=sp.run(args,cwd=repo,stdout=fd,stderr=sp.STDOUT,timeout=900)
    assert proc.returncode==want,(name,proc.returncode)
def prior(name):
    proof=json.loads((out/(name+".direct.receipt.json")).read_bytes())
    return git("show",proof["revision"]+":"+str(module))
def check(name,want):
    run(name,["core","step","check","--repo",repo,"--declaration",spec/"step.json","--work",root/name],want)
    shutil.copy(repo/spec/"verdict.json",out/(name+".verdict.json"))
    return json.loads((out/(name+".verdict.json")).read_bytes())

bad=prior("clear-findings")
good=prior("clean")
decl=(repo/spec/"step.json").read_bytes()
# Retain the whole bad history on a named ref. Recreate the step from the
# original separate test-pin commit. The scratch checkouts are trial-owned.
pin=git("log","--all","--format=%H","--grep=^pin ordered per-sink texts$").decode().strip()
assert len(pin)==40 and (repo/module).read_bytes()==bad
git("branch","-m","unprotected")
git("switch","-qc","step/streams",pin)
(repo/spec/"step.json").write_bytes(decl)
commit("declare the same unchanged compiler criterion",spec/"step.json")
with (repo/"tests/stream_monitor.rs").open("a") as f:
    f.write("\nmod captured_public_witness {\n"+(out/"regression.rs").read_text()+"}\n")
commit("pin full findings on the captured one-event input","tests/stream_monitor.rs")
for name,source,want in [("protected-bad",bad,1),("protected-repair",good,0)]:
    (repo/module).write_bytes(source)
    commit(name,module)
    v=check(name,want)
    if want:
        assert v["result"]=="refused" and any(c["name"]=="tests and fault runs" and c["result"]=="refused" for c in v["checks"])
    else:
        assert v["result"]=="accepted" and all(c["result"]=="pass" for c in v["checks"])
        shutil.copy(repo/spec/"evidence.json",out/"repair.evidence.json")
run("repair-record",["core","step","record","--repo",repo,"--declaration",spec/"step.json"],0)
commit("record the protected repair",spec,".kiro/steps/ledger.jsonl")
run("repair-guard",["core","step","guard","--repo",repo,"--branch","step/streams","--revision","HEAD"],0)
git("bundle","create",out/"specimen.bundle","--all")
git("bundle","verify",out/"specimen.bundle")
