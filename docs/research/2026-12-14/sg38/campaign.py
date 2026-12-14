from pathlib import Path
import hashlib
import json
import shutil
import subprocess as sp
import sys

root=Path("/trial")
repo=root/"reply"
out=root/"results/sg38"
spec=Path(".kiro/specs/replies")
decl=spec/"step.json"
module=Path("src/repair.rs")
variants=json.loads((root/"variants.json").read_text())


def git(*args):
    return sp.check_output(["git",*args],cwd=repo).decode().strip()


def commit(message,*paths):
    git("add","--",*paths)
    git("commit","-qm",message)


def save(path,data):
    path.write_text(json.dumps(data,indent=2)+"\n")


def read(path):
    return json.loads(path.read_text())


def run(name,args):
    with (out/(name+".log")).open("wb") as fd:
        return sp.run(args,cwd=repo,stdout=fd,stderr=sp.STDOUT,timeout=900).returncode


def declare():
    git("switch","-qc","step/replies")
    (repo/spec).mkdir(parents=True)
    config=read(root/"config.json")
    pins={path:hashlib.sha256((root/path).read_bytes()).hexdigest() for path in
          ("lower.py","criterion.py","solver/usr/bin/z3","parser.zip","rust.zip")}
    cmd=("import hashlib,json,pathlib,subprocess,sys; p=pathlib.Path('/trial'); "
         "ok=all(hashlib.sha256((p/k).read_bytes()).hexdigest()==v for k,v in json.loads(sys.argv[1]).items()); "
         "sys.exit(subprocess.call([sys.executable,'-B',p/'criterion.py']) if ok else 1)")
    command=["python3","-B","-c",cmd,json.dumps(pins,sort_keys=True)]
    data=dict(step="replies",spec="replies",branch="step/replies",base="main",language="rust",
              scope=config["files"],test_paths=config["test_paths"],test=config["test"],
              run={k:config[k] for k in ("timeout_floor_s","timeout_ceiling_s","workers","invalid_output_patterns","runner_evidence_patterns")},
              criteria=[dict(id="reply-effects",command=command)],
              outputs=dict(verdict=str(spec/"verdict.json"),evidence=str(spec/"evidence.json"),ledger=".kiro/steps/ledger.jsonl"))
    save(repo/decl,data)
    commit("declare finite reply check",decl)
    shutil.copy(repo/decl,out/"step.json")


def apply(name):
    (repo/module).write_text(variants[name])
    if git("diff","--name-only","--",module):
        commit(name,module)


def check(name,cli):
    before=set((root/"proofs").iterdir())
    if cli:
        command=["core","step","check","--repo",repo,"--declaration",decl,"--work",root/("check-"+name)]
    else:
        command=read(repo/decl)["criteria"][0]["command"]
    status=run(name,command)
    created=set((root/"proofs").iterdir())-before
    assert status in (0,1),(name,status)
    if cli:
        v=read(repo/spec/"verdict.json")
        assert v["revision"]==git("rev-parse","HEAD")
        save(out/(name+".verdict.json"),v)
        assert v["result"]==("accepted" if status==0 else "refused")
        print(name,v["result"],[c["name"] for c in v["checks"] if c["result"]!="pass"],flush=True)
        if created:
            e=read(repo/spec/"evidence.json")
            assert e["revision"]==v["revision"]
            save(out/(name+".evidence.json"),e)
    if created:
        path,=created
        receipt=read(path/"receipt.json")
        assert receipt["revision"]==git("rev-parse","HEAD")
        dest=out/name
        dest.mkdir()
        for f in path.iterdir():
            if f.suffix in (".json",".out",".smt2"):
                shutil.copy(f,dest)
        print(name,receipt.get("differences"),receipt.get("solver"),receipt.get("unsupported"),flush=True)
    else:
        assert cli and status==1
    return status


if __name__=="__main__":
    if sys.argv[1]=="direct":
        declare()
        for name in ("original","guard","write","skip","branch","early","repair"):
            apply(name)
            check(name,False)
    else:
        for name in sys.argv[2:]:
            apply(name)
            check("cli-"+name,True)
