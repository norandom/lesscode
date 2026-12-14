from itertools import product
from pathlib import Path
import hashlib
import json
import subprocess as sp
import shutil
from inspect_mir import Unsupported, function
from writers import joined

root = Path("/trial")
crate = root/"src"
module = crate/"src/stream_monitor.rs"
out = root/"results/sg33"
out.mkdir()
original = module.read_text()
sp.run(["python3",root/"refactor.py"],cwd=crate,check=True)
clean = module.read_text()
assert hashlib.sha256(clean.encode()).hexdigest()=="cca09ad03dd403604df08c887181526f9b8d4136b68391359057550d989f2dab"
line = "text_by_sink.entry(&event.sink).or_default().1.push_str(&event.payload);"
def replace(old, new):
    assert clean.count(old)==1
    return clean.replace(old,new)
sources = {
    "original":original, "clean":clean,
    "renamed":clean.replace("text_by_sink","outputs").replace("for event in","for sample in").replace("&event.","&sample."),
    "wrong-key":replace(line,line.replace("entry(&event.sink)","entry(&event.payload)")),
    "wrong-payload":replace(line,line.replace("push_str(&event.payload)","push_str(&event.sink)")),
    "wrong-slot":replace(line,line.replace(".1.push_str",".0.push_str")),
    "wrong-input":replace("for event in candidate","for event in baseline"),
    "conditional":replace(line,"if event.seq == 1 { "+line+" }"),
    "swapped-reader":replace("&base_text,\n            &cand_text,","&cand_text,\n            &base_text,"),
}
first=(1,0,1,0)
second=(2,0,1,1)
expected={"clean":second,"renamed":second,"wrong-key":(2,1,1,1),"wrong-payload":(2,0,0,1),
          "wrong-slot":(2,0,1,0),"wrong-input":(1,0,1,1)}
alphabet=list(product(("x","y"),("","a")))
histories=[h for n in range(3) for h in product(alphabet,repeat=n)]
def events(h):
    return [dict(sink=s,payload=p,seq=i) for i,(s,p) in enumerate(h,1)]
inputs=[[events(a),events(b)] for a,b in product(histories,repeat=2)]
wire="".join(json.dumps(word)+"\n" for word in inputs).encode()

def predictions(bindings):
    synthetic = []
    for word in inputs:
        texts = {}
        for writer in bindings["writers"]:
            for event in word[writer["input"]-1]:
                fields = (event["sink"],event["payload"])
                pair = texts.setdefault(fields[writer["key"]],["",""])
                pair[writer["slot"]] += fields[writer["payload"]]
        synthetic.append([events((sink,texts[sink][slot]) for sink in sorted(texts))
                          for slot in bindings["reader"]["report_slots"]])
    data = "".join(json.dumps(word)+"\n" for word in synthetic).encode()
    grouped = sp.check_output([root/"oracle"],input=data).splitlines()
    assert len(grouped)==len(reference)
    return [json.loads(row)+[r for r in json.loads(base) if r["kind"]=="OrderMismatch"]
            for row,base in zip(grouped,reference)]

records={}
for name,source in sources.items():
    module.write_text(source)
    mir=root/"current.mir"
    sp.run(["cargo","rustc","--lib","--locked","--offline","--","--emit=mir="+str(mir)],cwd=crate,check=True)
    body=function(mir.read_text(),"verify_stream_preservation")
    (out/(name+".mir")).write_text(body+"\n")
    sp.run(["cargo","build","--locked","--offline"],cwd=crate,check=True)
    if name in ("original","clean","renamed"):
        with (out/(name+".tests")).open("w") as log:
            sp.run(["cargo","nextest","run","--locked","--offline","--test","stream_monitor"],
                   cwd=crate,stdout=log,stderr=sp.STDOUT,check=True)
    rows=sp.check_output([crate/"target/debug/lesscode-core"],input=wire).splitlines()
    assert len(rows)==len(inputs)==441
    if name=="original":
        reference=rows
        shutil.copy(crate/"target/debug/lesscode-core",root/"oracle")
    changes=[i for i,(a,b) in enumerate(zip(rows,reference)) if a!=b]
    result={"source_sha256":hashlib.sha256(source.encode()).hexdigest(),"differences":len(changes),"inputs":len(rows)}
    if changes:
        i=changes[0]
        result.update(witness=inputs[i],before=json.loads(reference[i]),after=json.loads(rows[i]))
    try:
        result["bindings"]=joined(body)
        predicted=predictions(result["bindings"])
        result["prediction_errors"]=sum(json.loads(row)!=p for row,p in zip(rows,predicted))
        assert result["prediction_errors"]==0, name
    except Unsupported as exc:
        result["refusal"]=str(exc)
    records[name]=result
(out/"results.json").write_text(json.dumps(records,indent=2)+"\n")
for name,result in records.items():
    if name in expected:
        bindings=[tuple(w[k] for k in ("input","key","payload","slot")) for w in result["bindings"]["writers"]]
        assert bindings==[first,expected[name]], (name,bindings)
    else:
        assert "refusal" in result, name
    assert bool(result["differences"])==(name not in ("original","clean","renamed")),name
