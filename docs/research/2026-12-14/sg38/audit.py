"""Offline consistency checks for the archived experiment. Requires Python and Git."""
from pathlib import Path
from itertools import product
import hashlib
import json
import subprocess as sp
import sys
import tempfile

root=Path(sys.argv[1]).resolve()
assert __debug__, "run without -O"
spec=".kiro/specs/replies/"
words=[list(w) for n in range(1,4) for w in product(range(7),repeat=n)]
counts={"guard":(77,0),"write":(90,0),"skip":(90,0),"branch":(77,35),"early":(112,20)}
clean=["original","repair","cli-repair","protected-repair","repeat"]
skipped={"write","skip","branch","early"}


def load(name):
    return json.loads((root/name).read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def text(name):
    return (root/name).read_text()


def audit(repo):
    def show(rev,path):
        return sp.check_output(["git","show",rev+":"+path],cwd=repo)
    def commit(rev):
        return sp.check_output(["git","rev-parse",rev],cwd=repo).decode().strip()

    baseline=list(map(json.loads,text("baseline-repeat.jsonl").splitlines()))
    assert len(baseline)==399
    replay=load("replay.json")
    assert set(replay)==set(clean+list(counts)+["cli-guard"])
    for name in replay:
        folder=root/name
        case=name.removeprefix("cli-")
        r=load(folder/"receipt.json")
        assert load(folder/"inputs.json")==words
        actual=load(folder/"observed.json")
        assert actual["base"]==baseline and len(actual["step"])==399
        assert r["base"]==commit("main")
        for side,key in (("base","base"),("step","revision")):
            for path,digest in r["sources"][side].items():
                assert sha(show(r[key],path))==digest
        source=show(r["revision"],"src/repair.rs").decode()
        assert source==load("variants.json")[case if case in counts or case=="original" else "repair"]
        diff=[i for i in range(399) if baseline[i]!=actual["step"][i]]
        assert (len(diff),sum(max(words[i])<5 for i in diff))==counts.get(case,(0,0))
        assert len(diff)==r["differences"] and r["passed"]==(name in clean)
        if diff:
            assert r["minimal"]["index"]==diff[0]
            for label in ["minimal"]+(["solver_witness"] if case=="guard" else []):
                w=r[label]
                assert w["word"]==words[w["index"]] and w["index"] in diff
                assert all(w[s]==actual[s][w["index"]] for s in ("base","step"))
        if case in skipped:
            assert r["unsupported"] and "solver" not in r and not (folder/"query.smt2").exists()
        else:
            assert load(folder/"predicted.json")==actual
            assert r["prediction_errors"]=={"base":0,"step":0}
            assert r["solver"]==("sat" if diff else "unsat")==text(folder/"solver.out").splitlines()[0]
        assert replay[name]==dict(checked=399,solver=r.get("solver","withheld"))

    for name in [*("cli-"+a for a in counts),"cli-repair","protected-guard","protected-repair","repeat"]:
        verdict=load(name+".verdict.json")
        refused=[c["name"] for c in verdict["checks"] if c["result"]!="pass"]
        if name in clean:
            assert not refused and verdict["result"]=="accepted" and verdict["size"]["tokens"]==[2001,1995]
        else:
            failure={"cli-guard":"evidence for criteria","protected-guard":"tests and fault runs"}
            assert refused==[failure.get(name,"size")] and verdict["result"]=="refused"
        if name in replay:
            assert verdict["revision"]==load(name+"/receipt.json")["revision"]
    assert load("original.metrics")==load("repair-metrics.log")
    for a in ("original","repair"):
        assert "13 passed" in text("pin-"+a+".log")
    assert "1 failed" in text("pin-guard.log") and "12 passed" in text("original.tests")
    assert "recorded as accepted" in text("record.log") and "accepted" in text("final-guard.log")
    selected=load("current.json")
    assert selected["revision"]==commit("step/replies^")
    assert selected["manifest"]==sha((root/"repeat/manifest.json").read_bytes())
    for name in ("repeat","protected-repair"):
        manifest=load(name+"/manifest.json")
        assert manifest["attempt"]==load(name+".selection.json")["attempt"]
        assert (manifest["attempt"]==selected["attempt"])==(name=="repeat")
        assert manifest["revision"]==selected["revision"]
        for path,pair in manifest["files"].items():
            data=(root/name/path).read_bytes()
            assert [len(data),sha(data)]==pair
    assert text("repeat.native.json")==text("protected-repair.native.json")
    assert text("repeat/evidence.json")==text("protected-repair/evidence.json")
    changed={"previous","missing","altered","missing-query","altered-answer"}
    stale={"missing-verdict","moved-base","moved-source"}
    cases=load("challenges.json")
    assert set(cases)==changed|stale|{"control"}
    for name,row in cases.items():
        rev=row["commit"]
        assert row["record"]==row["guard"]==int(name in stale)
        assert row["appended"]==(name not in stale)
        assert ("recorded as accepted" in text(name+".record.log"))==row["appended"]
        assert (": accepted" in text(name+".guard.log"))==row["appended"]
        if name not in stale:
            assert commit(rev+"^")==selected["revision"] and row["base"]==selected["base"]
            assert show(rev,spec+"verdict.json")==text("repeat.native.json").encode()
            manifest=show(rev,spec+"manifest.json")
            matches=sha(manifest)==selected["manifest"]
            for path,pair in json.loads(manifest)["files"].items():
                if (name,path) in (("missing","evidence.json"),("missing-query","query.smt2")):
                    assert not sp.check_output(["git","ls-tree",rev,"--",spec+path],cwd=repo)
                    matches=False
                else:
                    data=show(rev,spec+path)
                    matches=matches and [len(data),sha(data)]==pair
            assert matches==row["artifacts_match"]==(name=="control")
    for name in ("original","clean","clear-findings","omit-key"):
        log=text("stream/pins/"+name+".log")
        assert ("1 failed" in log)==(name in ("clear-findings","omit-key"))


with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
    sp.run(["git","clone","-q","--mirror",root/"specimen.bundle",tmp],check=True)
    audit(tmp)
print("Verified 11 reply comparisons, nine checks, regression pins and nine record/guard controls.")
