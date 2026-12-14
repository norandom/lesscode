"""Finite compiler-independent model with an exhaustive observable replay check."""
from pathlib import Path
from itertools import product
import hashlib
import json
import re
import subprocess as sp
import tempfile
from lower import parse, effects, predict, Unsupported

root = Path("/trial")
repo = root / "reply"
out = Path(tempfile.mkdtemp(dir=root/"proofs"))
module = "src/repair.rs"
files = ["Cargo.toml","Cargo.lock","src/main.rs","src/lib.rs","src/request.rs","src/error.rs",module]
words = [word for n in range(1,4) for word in product(range(7),repeat=n)]
receipt = {"cases":len(words),"passed":False,"sources":{}}
executables = {}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git(*args):
    return sp.check_output(["git","-C",repo,*args])


def save(name, value):
    (out/name).write_text(json.dumps(value,sort_keys=True)+"\n")


def observe(side, cases):
    data = "".join(json.dumps(w)+"\n" for w in cases).encode()
    records = sp.check_output([executables[side]],input=data,timeout=15).splitlines()
    if len(records)!=len(cases):
        raise Unsupported("incomplete replay")
    return list(map(json.loads,records))


def build(side, revision):
    crate = out/side
    (crate/"src").mkdir(parents=True)
    receipt["sources"][side]={}
    for path in files:
        data=git("show",revision+":"+path)
        if side=="step" and data!=Path(path).read_bytes():
            raise Unsupported("stale worker "+path)
        if path!=module and data!=git("show",receipt["base"]+":"+path):
            raise Unsupported("changed driver or dependency "+path)
        (crate/path).write_bytes(data)
        receipt["sources"][side][path]=sha(data)
    target=root/"criterion-build"/side
    sp.run(["cargo","build","--offline","--locked","--target-dir",target],cwd=crate,check=True)
    exe=out/(side+".exe")
    exe.write_bytes((target/"debug/lesscode-model").read_bytes())
    exe.chmod(0o755)
    executables[side]=exe
    receipt[side+"_binary"]=sha(exe.read_bytes())
    return (crate/module).read_bytes()


def solve(models):
    # Intern complete predicted records across both arms by exact value.
    # No concrete driver output participates in the symbolic relation.
    ids={}
    lines=["(set-logic QF_UFLIA)","(declare-const history Int)",
           f"(assert (and (<= 0 history) (< history {len(words)})))"]
    for side,records in models.items():
        lines.append(f"(declare-fun {side} (Int) Int)")
        for i,row in enumerate(records):
            key=json.dumps(row,sort_keys=True)
            index=ids.setdefault(key,len(ids))
            lines.append(f"(assert (= ({side} {i}) {index}))")
    save("values.json",list(map(json.loads,ids)))
    lines.extend(["(assert (distinct (base history) (step history)))","(check-sat)"])
    def invoke():
        path=out/"query.smt2"
        path.write_text("\n".join(lines)+"\n")
        reply=sp.check_output([root/"solver/usr/bin/z3","-T:10",path],text=True,timeout=13)
        (out/"solver.out").write_text(reply)
        return reply.strip()
    answer=invoke()
    receipt["solver"]=answer
    if answer=="sat":
        lines.append("(get-value (history))")
        match=re.fullmatch(r"sat\s+\(\(history (\d+)\)\)",invoke())
        if not match:
            raise Unsupported("no solver witness")
        i=int(match[1])
        replay(i,"solver_witness")
    elif answer!="unsat":
        raise Unsupported("solver incomplete "+answer)


def replay(i,label):
    records=[observe(s,[words[i]])[0] for s in ("base","step")]
    if records[0]==records[1]:
        raise Unsupported("witness did not reproduce")
    receipt[label]=dict(index=i,word=words[i],base=records[0],step=records[1])


def criterion():
    receipt["base"]=git("rev-parse","main").decode().strip()
    receipt["revision"]=git("rev-parse","step/replies").decode().strip()
    source={s:build(s,receipt[key]) for s,key in [("base","base"),("step","revision")]}
    if sha(source["base"])!="d6bd4bd587fbfb0ddb3c1e8eeb772aa5cd6e949ed910892a46752834325a63fe":
        raise Unsupported("unqualified baseline")
    actual={s:observe(s,words) for s in source}
    save("inputs.json",words)
    save("observed.json",actual)
    if observe("base",words)!=actual["base"]:
        raise Unsupported("unstable baseline")
    different=[i for i in range(len(words)) if actual["base"][i]!=actual["step"][i]]
    receipt.update(differences=len(different),initial_differences=sum(max(words[i])<5 for i in different))
    if different:
        replay(different[0],"minimal")
    programs={}
    prefixes={}
    for side,data in source.items():
        prefixes[side],programs[side]=parse(data)
        save(side+".ir.json",programs[side])
    if prefixes["base"]!=prefixes["step"]:
        raise Unsupported("changed helper, declarations or signature")
    if effects(programs["base"])!=effects(programs["step"]):
        raise Unsupported("changed nesting of calls, branches, writes or exits")
    models={s:[predict(ir,word) for word in words] for s,ir in programs.items()}
    save("predicted.json",models)
    receipt["prediction_errors"]={s:sum(a!=b for a,b in zip(models[s],actual[s])) for s in models}
    if any(receipt["prediction_errors"].values()):
        raise Unsupported("incorrect per-arm model")
    solve(models)
    receipt["passed"]=not different and receipt["solver"]=="unsat"


try:
    criterion()
except Unsupported as error:
    receipt["unsupported"]=str(error)
save("receipt.json",receipt)
raise SystemExit(0 if receipt["passed"] else 1)
