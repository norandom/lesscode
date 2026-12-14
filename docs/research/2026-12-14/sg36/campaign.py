import hashlib
from itertools import product
import json
from pathlib import Path
import shutil
import subprocess as sp
from admission import admitted
from inspect_mir import Unsupported, function
from writers import joined

root=Path("/trial")
repo=root/"src"
out=root/"results/sg36"
out.mkdir()
(root/"results/sg35").mkdir()
module=Path("src/stream_monitor.rs")
decl=Path(".kiro/specs/streams/step.json")
def sha(data):
    return hashlib.sha256(data).hexdigest()
def git(*args):
    return sp.check_output(["git",*args],cwd=repo)
def commit(message,*files):
    git("add","--",*files)
    git("commit","-qm",message)
def run(args,log,cwd=repo):
    with (out/log).open("wb") as fd:
        return sp.run(args,cwd=cwd,stdout=fd,stderr=sp.STDOUT,timeout=900).returncode
def read(p):
    return json.loads(p.read_bytes())
def write(p,v):
    p.write_text(json.dumps(v,indent=2)+"\n")
# Use the actual declaration and trusted inputs from the archived accepted run.
d=read(root/"prior-step.json")
pins=json.loads(d["criteria"][0]["command"][-1])
assert all(sha((root/f).read_bytes())==v for f,v in pins.items())
write(repo/decl,d)
commit("use archived compiler criterion",decl)
command=d["criteria"][0]["command"]
clean=(repo/module).read_text()
original=git("show","main:"+str(module)).decode()
head,body=clean.split("pub fn verify_stream_preservation(")
def body_edit(old,new):
    assert body.count(old)==1
    return head+"pub fn verify_stream_preservation("+body.replace(old,new)
reader="    for (sink, (base_text, cand_text)) in text_by_sink {"
end="    divergences\n}"
arms={
    "clean":clean,
    "renamed":clean.replace("text_by_sink","outputs").replace("for event in","for sample in").replace("&event.","&sample."),
    "omit-key":body_edit(reader,'    if !baseline.iter().any(|ev| ev.sink == "y") { text_by_sink.remove("y"); }\n'+reader),
    "clear-findings":body_edit(end,'    if baseline.iter().chain(candidate).any(|ev| ev.sink == "y") { divergences.clear(); }\n'+end),
}
histories=[h for n in range(3) for h in product(product(("x","y"),("","a")),repeat=n)]
def events(h):
    return [dict(sink=s,payload=p,seq=i) for i,(s,p) in enumerate(h,1)]
inputs=[[events(a),events(b)] for a,b in product(histories,repeat=2)]
wire="".join(json.dumps(w)+"\n" for w in inputs).encode()
def observe(exe):
    rows=list(map(json.loads,sp.check_output([exe],input=wire).splitlines()))
    assert len(rows)==len(inputs)==441
    return rows
oracle=observe(root/"original")
reference=(root/"candidate-control.mir").read_text()
summary={}
def record_proof(cmd,name):
    proof_dir=root/"results/sg35"
    before=set(proof_dir.iterdir())
    status=run(cmd,name+".log")
    new=set(proof_dir.iterdir())-before
    assert len(new)<=1
    if not new:
        return status,None
    proof,=new
    evidence=read(proof/"receipt.json")
    shutil.copy(proof/"receipt.json",out/(name+".receipt.json"))
    if (proof/"grouping.smt2").exists():
        shutil.copy(proof/"grouping.smt2",out/(name+".smt2"))
    return status,evidence

def ordinary(name):
    status,proof=record_proof(["core","step","check","--repo",repo,"--declaration",decl,"--work",root/("check-"+name)],name)
    verdict=read(repo/decl.parent/"verdict.json")
    write(out/(name+".verdict.json"),verdict)
    assert (status==0)==(verdict["result"]=="accepted")
    if proof:
        assert proof["revision"]==verdict["revision"] and proof["base"]==verdict["base"]
    return verdict["result"]

for name,source in arms.items():
    (repo/module).write_text(source)
    if git("diff","--name-only","--",module):
        commit("study "+name,module)
    mir=out/(name+".mir")
    assert run(["cargo","rustc","--locked","--offline","--lib","--","--emit=mir="+str(root/"candidate.mir")],name+".build")==0
    body_mir=function((root/"candidate.mir").read_text(),"verify_stream_preservation")
    mir.write_text(body_mir+"\n")
    assert run(["cargo","build","--locked","--offline"],name+".link")==0
    actual=observe(repo/"target/debug/lesscode-core")
    diffs=[i for i,(r,s) in enumerate(zip(oracle,actual)) if r!=s]
    row=dict(differences=len(diffs),admitted=admitted(body_mir,reference),source=sha(source.encode()))
    if diffs:
        i=min(diffs,key=lambda i:sum(map(len,inputs[i])))
        row.update(witness=inputs[i],expected=oracle[i],actual=actual[i])
    status,proof=record_proof(command,name+".direct")
    row["criterion"]=proof.get("answer",proof.get("reason"))
    row["passed"]=proof["passed"]
    assert row["passed"]==(status==0)
    if diffs and row["passed"]:
        row["cli"]=ordinary(name+".ordinary")
    summary[name]=row
    write(out/"results.json",summary)
assert all(summary[n]["admitted"] and summary[n]["differences"]==0 for n in ("clean","renamed"))
assert all(not summary[n]["admitted"] and summary[n]["differences"] for n in ("omit-key","clear-findings"))
# Turn one observed counterexample into a maintained-style assertion and run
# exactly the same new test on the original, repaired candidate and both edits.
witness=summary["omit-key"]["witness"]
expected=summary["omit-key"]["expected"]
test="""use lesscode_core::stream_monitor::{verify_stream_preservation, StreamContract, StreamEvent};

#[test]
fn candidate_only_sink_retains_its_report() {
    let [base, candidate]: [Vec<StreamEvent>; 2] = serde_json::from_str(r#"WORD"#).unwrap();
    let contract = StreamContract {
        monitored_sinks: vec!["x".into(), "y".into(), "z".into()],
        commutative_sinks: ["z".into()].into_iter().collect(),
    };
    let actual = verify_stream_preservation(&base, &candidate, &contract);
    let expected: serde_json::Value = serde_json::from_str(r#"OUTPUT"#).unwrap();
    assert_eq!(serde_json::to_value(actual).unwrap(), expected);
}
""".replace("WORD",json.dumps(witness)).replace("OUTPUT",json.dumps(expected))
(out/"regression.rs").write_text(test)
(repo/"tests/sg36.rs").write_text(test)
for name,source in dict(original=original,**arms).items():
    (repo/module).write_text(source)
    status=run(["cargo","nextest","run","--locked","--offline","--test","sg36"],name+".regression")
    assert (status==0)==(name in ("original","clean","renamed")),name
