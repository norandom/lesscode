"""Run inside the disposable Linux SG28 repository after its plan and pin."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess as sp
import sys

root=Path("/trial")
repo=root/"src"
out=root/"results/sg35"
out.mkdir()
spec=Path(".kiro/specs/streams")
decl=spec/"step.json"
module=Path("src/stream_monitor.rs")
def git(*args,cwd=repo):
    return sp.check_output(["git",*args],cwd=cwd).decode().strip()
def run(name,args,want,cwd=repo):
    with (out/(name+".log")).open("wb") as fd:
        got=sp.run(args,cwd=cwd,stdout=fd,stderr=sp.STDOUT,timeout=900).returncode
    assert got==want,(name,got,want)
def proof(name,args,want,cwd=repo):
    previous=set(out.glob("proof-*"))
    run(name,args,want,cwd)
    created,=set(out.glob("proof-*"))-previous
    created.rename(out/name)
    return json.loads((out/name/"receipt.json").read_text())
def commit(message,*files,cwd=repo):
    git("add","--",*files,cwd=cwd)
    git("commit","-qm",message,cwd=cwd)
def read(path):
    return json.loads(path.read_text())
def check(name,want):
    data=proof(name,["core","step","check","--repo",repo,"--declaration",decl,"--work",root/("check-"+name)],want)
    for artifact in ("verdict","evidence"):
        shutil.copy(repo/spec/(artifact+".json"),out/(name+"."+artifact+".json"))
    verdict,evidence=[read(out/(name+"."+a+".json")) for a in ("verdict","evidence")]
    assert data["base"]==verdict["base"]==evidence["base"]
    assert data["revision"]==verdict["revision"]==evidence["revision"]
    assert evidence["criteria"][0]["passed"]==data["passed"]==(want==0)
    return data,verdict

def sha(data):
    return hashlib.sha256(data).hexdigest()
trusted={}
for f in ("Cargo.toml","Cargo.lock","src/lib.rs","src/main.rs",str(module)):
    data=sp.check_output(["git","show","main:"+f],cwd=repo)
    if f==str(module):
        assert sha(data)=="727644d858d6bce601edf004647987c4bf953baf2e0e4db3cb4de948997704f0"
        trusted["prefix"]=sha(data.split(b"pub fn verify_stream_preservation(")[0])
    else:
        trusted[f]=sha(data)
(root/"trusted.json").write_text(json.dumps(trusted,sort_keys=True))
bundle={f:sha((root/f).read_bytes()) for f in ("criterion.py","compare.py","vectors.py","writers.py","inspect_mir.py","control.mir","trusted.json")}
# The declaration pins the external research inputs before starting the criterion.
launcher=("import hashlib,json,pathlib,subprocess,sys; p=pathlib.Path('/trial'); "
          "pins=json.loads(sys.argv[1]); "
          "ok=all(hashlib.sha256((p/k).read_bytes()).hexdigest()==v for k,v in pins.items()); "
          "sys.exit(subprocess.call([sys.executable,'-B',str(p/'criterion.py')]) if ok else 1)")
command=["python3","-c",launcher,json.dumps(bundle,sort_keys=True)]
d=read(repo/decl)
d["criteria"]=[{"id":"compiler-stream-grouping","command":command}]
(repo/decl).write_text(json.dumps(d,indent=2)+"\n")
commit("declare two-sided compiler criterion",decl)
shutil.copy(repo/decl,out/"step.json")
clean=(repo/module).read_text()
assert sha(clean.encode())=="cca09ad03dd403604df08c887181526f9b8d4136b68391359057550d989f2dab"
data,v=check("accepted",0)
assert data["answer"]=="unsat" and v["size"]["tokens"]==[1222,1109] and all(c["result"]=="pass" for c in v["checks"])
run("record",["core","step","record","--repo",repo,"--declaration",decl],0)
commit("record accepted revision",spec,".kiro/steps/ledger.jsonl")
shutil.copy(repo/".kiro/steps/ledger.jsonl",out/"ledger.jsonl")
guard=["core","step","guard","--repo",repo,"--branch","step/streams","--revision","HEAD"]
run("guard",guard,0)

def change(source,old,new):
    assert source.count(old)==1
    return source.replace(old,new)
unsupported=change(clean,"            &cand_text,","            cand_text.as_str(),")
(repo/module).write_text(unsupported)
commit("compile equivalent unsupported reader",module)
run("stale-guard",guard,1)
bad,v=check("unsupported",1)
assert not bad["passed"] and "as_str" in bad["reason"]
assert v["checks"][-1]["name"]=="evidence for criteria" and v["result"]=="refused"

# A changed worker tree at the same commit must never use the previous proof.
(repo/module).write_text(clean)
dirty=proof("dirty-worker",command,1)
assert dirty["reason"]=="worker differs from revision: "+str(module)

wrong=change(clean,".1.push_str(&event.payload)",".0.push_str(&event.payload)")
(repo/module).write_text(wrong)
commit("change candidate destination slot",module)
wrong_data=proof("wrong-slot",command,1)
assert wrong_data["answer"]=="sat"

alternate=root/"altered"
git("worktree","add","-qb","closure-base",str(alternate),"main")
base_source=(alternate/module).read_text()
(alternate/module).write_text(change(base_source,"cand_by_sink.get(sink).map_or(String::new(), |v| v.concat())",
                                    'cand_by_sink.get(sink).map_or(String::new(), |v| v.join(""))'))
commit("compile unsupported baseline closure",module,cwd=alternate)
(repo/module).write_text(clean)
d["base"]="closure-base"
(repo/decl).write_text(json.dumps(d,indent=2)+"\n")
commit("compare to alternate baseline",decl,module)
closure=proof("changed-closure",command,1)
assert closure["reason"]=="unsupported closure computation"
assert closure["base"]!=data["base"]
shutil.copy(root/"results/plan.json",out/"plan.json")
assert not read(out/"plan.json")["incomplete"]
(out/"tools.txt").write_text("\n".join(sp.check_output(args,text=True).strip() for args in
    (["core","--version"],["rustc","-Vv"],[root/"solver/usr/bin/z3","--version"]))+"\n")
