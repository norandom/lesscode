"""One ordered native selection pass, or audit the archived outputs without executing them."""
from pathlib import Path
import hashlib, json, os, subprocess, sys, time
from fixture import observations, scope

prev = Path("prev")
logs = prev/"logs"
old = prev/"review-work"
out = Path("results")
read = lambda file: json.loads(file.read_text())
digest = lambda file: hashlib.sha256(file.read_bytes()).hexdigest()
original = logs/"original/step-config.json"
cases = ("python", "covered", "absent", "crossing")

def history():
    saved = {}
    for case in ("original","equivalent","fault","protected","repair"):
        verdict = read(logs/case/"specs/trial/verdict.json")
        saved[case] = [verdict["revision"], verdict["result"],
            (logs/f"{case}-tests.out").read_text().splitlines()[-1]]
    return saved

def run(name):
    repo = {"python":"py","crossing":"bridge"}.get(name,"rust")
    step = "trial" if name=="python" else "share"
    root = out/name
    root.mkdir()
    cmd = ["native/target/debug/lesscode-core","step","plan","--repo",repo,
           "--declaration",f".kiro/specs/{step}/step.json","--work",str(root/"work"),
           "--out",str(root/"selection.json")]
    env = os.environ.copy()
    if name=="python":
        env["ORDINARY"] = str(original)
        cmd += ["--workers","2"]
        (root/"history.json").write_text(json.dumps(history(),indent=2))
    if name!="absent":
        cmd += ["--solver-path","/trial/tools/z3"]
    start = time.time_ns()
    with (root/"stdout").open("wb") as stdout, (root/"stderr").open("wb") as stderr:
        p = subprocess.run(cmd,env=env,stdout=stdout,stderr=stderr,timeout=30)
    (root/"command.json").write_text(json.dumps([cmd,start,time.time_ns(),p.returncode]))
    p.check_returncode()

def python_scope(result,base):
    assert result["provider"] is None, "false provider"
    assert len(base["inputs"])==13
    saved = read(out/"python/history.json")
    assert saved==history()
    for case,(_,verdict,tests) in saved.items():
        assert verdict==("refused" if case=="protected" else "accepted")
        assert tests.startswith({"repair":"42 passed","protected":"1 failed, 41 passed"}.get(case,"41 passed"))
    for arm,receipt,sites,excluded,count in [
            ("reviewed",old/"faults/plan-run.json",327,107,115),
            ("ordinary",logs/"original/step-run.json",3,431,1)]:
        prior = read(receipt)
        selection = result[arm]
        files = selection["files"]
        assert sum(len(f["sites"]) for f in files.values())==sites==prior["sites"]
        assert selection["excluded"]==excluded==prior["sites_not_selected"]
        assert selection["bare"]==prior["sites_without_operator"]
        assert selection["invalid"]==prior["invalid_before_run"]==0
        assert all(base["inputs"][f]["sha256"]==h for f,h in prior["source_files_sha256"].items())
        jobs = {j["number"]:j for f in files.values() for j in f["jobs"]}
        assert len(prior["mutants"])==count
        for row in prior["mutants"]:
            assert jobs[row["number"]]=={k:row[k] for k in ("number","site","operator","sha256")}, "job"
        assert len(jobs)>=count if arm=="reviewed" else len(jobs)==1
    assert set(result["same_scope"])==set(base["run"]["files"])
    for f,equal in result["same_scope"].items():
        a,b = [result[k]["files"][f] for k in ("reviewed","ordinary")]
        assert b["functions"]==read(original)["functions"][f]
        assert a["functions"]==base["run"]["functions"].get(f)
        print(f,*(len(x[k]) for x in (a,b) for k in ("sites","jobs")),equal)
        if f.endswith("/serializer.py"):
            assert equal and a["functions"]==b["functions"]==["load"]
            assert a["sites"]==b["sites"] and len(a["jobs"])==len(b["jobs"])==1
            for key in ("site","operator","sha256"):
                assert a["jobs"][0][key]==b["jobs"][0][key]
        else:
            assert a["functions"] is None and b["functions"]==[] and not b["jobs"] and not b["sites"]
            assert equal==(not a["sites"])

def check(name,change=None):
    root = out/name
    work = root/"work"
    result = read(root/"selection.json")
    obligation = read(work/"obligation.json")
    baseline = read(work/"baseline.json")
    _,start,end,rc = read(root/"command.json")
    if change:
        change(result)
    assert rc==0 and 0<result["selection_us"]<=result["elapsed_us"]<=5000000 and end-start<=5e9
    assert not (work/"faults").exists() and not (work/"submission.json").exists()
    assert result["preflight"]["status"]==("blocked" if name=="absent" else "verified"), "solver"
    assert obligation["baseline_sha256"]==digest(work/"baseline.json")
    for f,v in baseline["inputs"].items():
        assert digest(work/"source"/f)==v["sha256"]
    assert read(work/"run.json")==baseline["run"]
    assert obligation["required"] and obligation["domain"]["cases"]==4109
    for key in ("domain","controls","solver","adapter","required","schema","arm_seconds"):
        assert obligation[key]==read(old/"obligation.json")[key]
    pairs = obligation["pairs"]
    assert len(pairs)==8 and [p["location"] for p in pairs]==baseline["run"]["files"]
    assert [{k:v for k,v in p.items() if k not in ("coverage","reason")} for p in pairs]==baseline["review"]["pairs"]
    files = result["reviewed"]["files"]
    assert sorted(files)==sorted(baseline["run"]["files"])
    print(name,result["selection_us"],result["elapsed_us"],(end-start)/1e6,
          sum(len(f["sites"]) for f in files.values()),sum(len(f["jobs"]) for f in files.values()))
    if name=="python":
        for f in ("obligation.json","baseline.json","run.json"):
            assert (work/f).read_bytes()==(old/f).read_bytes()
        assert all(p["coverage"]=="unsupported" and p["observations"]==[
            "return or error","stream cursor","signer selection"] for p in pairs)
        python_scope(result,baseline)
        return
    assert all(p["observations"]==observations for p in pairs)
    for k in scope.keys()-{"source_root"}:
        assert baseline["run"][k]==scope[k]
    assert all(files[f]["functions"]==scope["functions"][f] for f in files)
    assert all(not v["jobs"] and not v["sites"] for f,v in files.items() if f!="src/measure.rs")
    assert files["src/measure.rs"]["jobs"]
    if name!="covered":
        prior = out/"covered"
        assert result["reviewed"]==read(prior/"selection.json")["reviewed"]
        if name=="absent":
            assert (work/"obligation.json").read_bytes()==(prior/"work/obligation.json").read_bytes()
            assert "no --solver-path" in result["preflight"]["reason"]
        else:
            before = read(prior/"work/baseline.json")
            for f,v in baseline["inputs"].items():
                assert (v==before["inputs"][f])==(f!=".kiro/observers.json")
            assert result["provider"] is None and obligation["effects"] is None
            assert all(p["coverage"]=="partial" for p in pairs)
            assert [p["location"] for p in pairs if p["crossing"]]==["src/main.rs"]
            assert next(p for p in pairs if p["crossing"])["reason"]=="unverified component crossing"
            return
    assert result["provider"]==obligation["adapter"]=="rust-trial-thresholds-v1"
    assert obligation["effects"]["observations"]==observations
    assert all(p["coverage"]=="covered" and not p["crossing"] for p in pairs)

if __name__=="__main__":
    assert __debug__ and sys.argv[1] in ("run","audit","challenge")
    if sys.argv[1]=="challenge":
        for name,reason,change in [
            ("python","false provider",lambda r:r.update(provider="rust-trial-thresholds-v1")),
            ("python","job",lambda r:next(f["jobs"][0] for f in r["ordinary"]["files"].values() if f["jobs"]).update(sha256="wrong")),
            ("absent","solver",lambda r:r["preflight"].update(status="verified"))]:
            try:
                check(name,change)
            except AssertionError as e:
                assert str(e)==reason
                print("rejected",reason)
            else:
                raise AssertionError("missed "+reason)
    else:
        for name in cases:
            if sys.argv[1]=="run":
                run(name)
            check(name)
        print("all controls matched")
