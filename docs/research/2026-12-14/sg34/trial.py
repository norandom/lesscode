"""Compile the two implementations and check their separately extracted grouping semantics."""
import hashlib
from itertools import product
import json
from pathlib import Path
import shutil
import subprocess as sp
from inspect_mir import Unsupported, function
from vectors import closures, extract
from writers import joined

root=Path("/trial")
crate=root/"src"
module=crate/"src/stream_monitor.rs"
out=root/"results/sg34"
out.mkdir()
original=module.read_text()
assert hashlib.sha256(original.encode()).hexdigest()=="727644d858d6bce601edf004647987c4bf953baf2e0e4db3cb4de948997704f0"
sp.run(["python3",root/"refactor.py"],cwd=crate,check=True)
candidate=module.read_text()
control=(root/"control.mir").read_text()
def change(old,new):
    assert original.count(old)==1
    return original.replace(old,new)
reader="cand_by_sink.get(sink).map_or(String::new(), |v| v.concat())"
sources={
    "original":original, "candidate":candidate,
    "renamed":original.replace("base_by_sink","expected_groups").replace("cand_by_sink","actual_groups").replace("all_sinks","keys_to_report"),
    "payload":change("cand_by_sink.entry(&ev.sink).or_default().push(&ev.payload)","cand_by_sink.entry(&ev.sink).or_default().push(&ev.sink)"),
    "keys":change("extend(cand_by_sink.keys()", "extend(base_by_sink.keys()"),
    "lookup":change(reader,reader.replace("cand_by_sink","base_by_sink")),
    "default":change(reader,reader.replace("String::new()", 'String::from("missing")')),
    "closure":change(reader,reader.replace("v.concat()", 'v.join("|")')),
}

def events(items):
    return [dict(sink=s,payload=p,seq=i) for i,(s,p) in enumerate(items,1)]
histories=[h for n in range(3) for h in product(product(("x","y"),("","a")),repeat=n)]
inputs=[[events(a),events(b)] for a,b in product(histories,repeat=2)]
def replay(exe,words):
    wire="".join(json.dumps(word)+"\n" for word in words).encode()
    rows=list(map(json.loads,sp.check_output([exe],input=wire).splitlines()))
    assert len(rows)==len(words)==441
    return rows

def project(bindings,word):
    if "reads" in bindings:
        maps={w["map"]:{} for w in bindings["writers"]}
        for w in bindings["writers"]:
            for event in word[w["input"]-1]:
                fields=(event["sink"],event["payload"])
                maps[w["map"]].setdefault(fields[w["key"]],[]).append(fields[w["payload"]])
        keys=set().union(*(maps[m] for m in bindings["keys"]))
        return {s:["".join(maps[r["map"]][s]) if s in maps[r["map"]] else r["missing"]
                   for r in bindings["reads"]] for s in sorted(keys)}
    texts={}
    for w in bindings["writers"]:
        for event in word[w["input"]-1]:
            fields=(event["sink"],event["payload"])
            texts.setdefault(fields[w["key"]],["",""])[w["slot"]]+=fields[w["payload"]]
    return {s:[texts[s][i] for i in bindings["reader"]["report_slots"]] for s in sorted(texts)}

records={}
for name,source in sources.items():
    module.write_text(source)
    mir=root/"current.mir"
    sp.run(["cargo","rustc","--lib","--locked","--offline","--","--emit=mir="+str(mir)],cwd=crate,check=True)
    full=mir.read_text()
    body=function(full,"verify_stream_preservation")
    artifact="\n\n".join([body,*closures(full)])+"\n"
    (out/(name+".mir")).write_text(artifact)
    sp.run(["cargo","build","--locked","--offline"],cwd=crate,check=True)
    binary=crate/"target/debug/lesscode-core"
    actual=replay(binary,inputs)
    if name=="original":
        reference=actual
        shutil.copy(binary,root/"reporter")
    diffs=[i for i in range(len(inputs)) if actual[i]!=reference[i]]
    result=dict(source_sha256=hashlib.sha256(source.encode()).hexdigest(),differences=len(diffs))
    if diffs:
        i=diffs[0]
        result.update(witness=inputs[i],before=reference[i],after=actual[i])
    if name in ("original","candidate","renamed"):
        with (out/(name+".tests")).open("w") as log:
            sp.run(["cargo","nextest","run","--locked","--offline","--test","stream_monitor"],cwd=crate,stdout=log,stderr=sp.STDOUT,check=True)
    try:
        # Select by the append operation actually present in compiler output.
        bindings=joined(body) if " = String::push_str(" in body else extract(artifact,control)
        projected=[project(bindings,word) for word in inputs]
        synthetic=[[events((s,row[s][slot]) for s in row) for slot in (0,1)] for row in projected]
        reports=replay(root/"reporter",synthetic)
        predicted=[report+[r for r in base if r["kind"]=="OrderMismatch"] for report,base in zip(reports,reference)]
        if name=="original":
            baseline=projected
        result.update(bindings=bindings,prediction_errors=sum(a!=b for a,b in zip(predicted,actual)),
                      grouping_differences=sum(a!=b for a,b in zip(projected,baseline)))
    except Unsupported as exc:
        result["refusal"]=str(exc)
    records[name]=result
(out/"results.json").write_text(json.dumps(records,indent=2)+"\n")
for name,result in records.items():
    if name in ("default","closure"):
        assert "refusal" in result,(name,result)
    else:
        assert result["prediction_errors"]==0 and bool(result["grouping_differences"])==(name in ("payload","keys","lookup")),name
    assert bool(result["differences"])==(name not in ("original","candidate","renamed")),name
