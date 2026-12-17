"""Preserve the failed time check. Verify the saved Python controls independently."""
from study import *

def failed_cost():
    root = out/"python"
    work = root/"work"
    result = read(root/"selection.json")
    _,start,end,rc = read(root/"command.json")
    assert rc==0 and 0<result["selection_us"]<result["elapsed_us"] and result["elapsed_us"]>5000000
    assert 5e9<end-start<30e9
    try:
        check("python")
    except AssertionError as e:
        assert e.__traceback__.tb_next.tb_lineno==92
        print("FAIL 5s target", result["selection_us"],result["elapsed_us"],(end-start)/1e6)
    else:
        raise AssertionError("timing failure lost")
    assert not (work/"faults").exists() and not (work/"submission.json").exists()
    assert result["preflight"]["status"]=="verified"
    for f in ("obligation.json","baseline.json","run.json"):
        assert (work/f).read_bytes()==(old/f).read_bytes()
    base = read(work/"baseline.json")
    obligation = read(work/"obligation.json")
    assert obligation["baseline_sha256"]==digest(work/"baseline.json")
    assert obligation["required"] and obligation["effects"] is None
    for f,v in base["inputs"].items():
        assert digest(work/"source"/f)==v["sha256"]
    assert read(work/"run.json")==base["run"]
    assert len(obligation["pairs"])==8
    for pair,row in zip(base["review"]["pairs"],obligation["pairs"],strict=True):
        assert row==dict(pair,coverage="unsupported",reason="outside the reviewed threshold adapter")
        assert pair["observations"]==["return or error","stream cursor","signer selection"]
    python_scope(result,base)
    for arm in ("reviewed","ordinary"):
        files = result[arm]["files"]
        assert set(files)==set(base["run"]["files"])
        jobs = sorted(j["number"] for f in files.values() for j in f["jobs"])
        assert jobs==list(range(1,len(jobs)+1)) and len(jobs)<=1000
        print(arm,len(jobs),"jobs")

assert __debug__ and sys.argv[1] in ("remaining","audit","challenge")
failed_cost()
if sys.argv[1]=="challenge":
    for reason,change in [
        ("false provider",lambda r:r.update(provider="rust-trial-thresholds-v1")),
        ("job",lambda r:next(f["jobs"][0] for f in r["ordinary"]["files"].values() if f["jobs"]).update(sha256="wrong")),
        ("solver",lambda r:r["preflight"].update(status="verified"))]:
        try:
            if reason=="solver":
                check("absent",change)
            else:
                r = read(out/"python/selection.json")
                change(r)
                python_scope(r,read(old/"baseline.json"))
        except AssertionError as e:
            assert str(e)==reason
            print("rejected",reason)
        else:
            raise AssertionError(reason)
else:
    for name in cases[1:]:
        if sys.argv[1]=="remaining":
            run(name)
        check(name)
    elapsed = [read((out/c)/"command.json")[1:3] for c in cases]
    assert sum(b-a for a,b in elapsed)<120e9
    print("controls matched, cost rejected")
