"""Compile each frozen variant, inspect MIR and replay the compiled caller."""
from itertools import product
from pathlib import Path
import hashlib
import json
import re
import subprocess as sp
from inspect_mir import Unsupported, function, inspect

root = Path("/trial")
crate = root/"src"
module = crate/"src/stream_monitor.rs"
out = root/"results/sg32"
out.mkdir()
original = module.read_text()
sp.run(["python3", root/"refactor.py"], cwd=crate, check=True)
clean = module.read_text()
assert hashlib.sha256(clean.encode()).hexdigest() == "cca09ad03dd403604df08c887181526f9b8d4136b68391359057550d989f2dab"
pre, body = clean.split("pub fn verify_stream_preservation(")
def variant(old, new):
    assert body.count(old) == 1
    return pre+"pub fn verify_stream_preservation("+body.replace(old,new)

renamed = body
for before, after in {"text_by_sink":"collected", "base_text":"expected", "cand_text":"observed",
                      "event":"sample", "divergences":"findings"}.items():
    renamed = re.sub(r"\b"+before+r"\b", after, renamed)
renamed = renamed.replace("        check_sink_content(", "        let expected_view: &str = &expected;\n        let observed_view: &str = &observed;\n        check_sink_content(")
renamed = renamed.replace("            &expected,", "            expected_view,").replace("            &observed,", "            observed_view,")
sources = {
    "original": original, "clean": clean, "renamed-views": pre+"pub fn verify_stream_preservation("+renamed,
    "swapped": variant("&base_text,\n            &cand_text,", "&cand_text,\n            &base_text,"),
    "duplicated": variant("&cand_text,", "&base_text,"),
    "trimmed": variant("&cand_text,", "cand_text.trim(),"),
    "decoy-map": variant("in text_by_sink {", "in BTreeMap::<&str, (String, String)>::new() {"),
}
# The public driver treats x as ordered. Whitespace makes trim observable.
histories = [seq for n in range(3) for seq in product(("", "a", " b "), repeat=n)]
pairs = list(product(histories, repeat=2))
def events(seq):
    return [dict(sink="x", payload=value, seq=i) for i,value in enumerate(seq,1)]
inputs = [list(map(events, pair)) for pair in pairs]
wire = "".join(json.dumps(pair)+"\n" for pair in inputs).encode()
summary = {}
for name, source in sources.items():
    module.write_text(source)
    mir = root/"current.mir"
    sp.run(["cargo","rustc","--locked","--offline","--lib","--","--emit=mir="+str(mir)], cwd=crate, check=True)
    body_mir = function(mir.read_text(),"verify_stream_preservation")
    (out/(name+".mir")).write_text(body_mir+"\n")
    sp.run(["cargo","build","--locked","--offline"], cwd=crate, check=True)
    rows = sp.check_output([crate/"target/debug/lesscode-core"],input=wire).splitlines()
    assert len(rows)==len(inputs)==169
    if name=="original":
        reference=rows
    if name in ("original","clean","renamed-views"):
        with (out/(name+".tests")).open("w") as log:
            sp.run(["cargo","nextest","run","--locked","--offline","--test","stream_monitor"],
                   cwd=crate,stdout=log,stderr=sp.STDOUT,check=True)
    result = {"source_sha256":hashlib.sha256(source.encode()).hexdigest()}
    try:
        result["bindings"] = inspect(body_mir)
    except Unsupported as exc:
        result["refusal"] = str(exc)
    differences = [i for i,(a,b) in enumerate(zip(rows,reference)) if a!=b]
    result.update(cases=len(rows), public_differences=len(differences))
    if differences:
        i=differences[0]
        result.update(witness=inputs[i], original=json.loads(reference[i]), changed=json.loads(rows[i]))
    summary[name]=result
(out/"results.json").write_text(json.dumps(summary,indent=2)+"\n")
for name, result in summary.items():
    assert ("bindings" in result) == (name in ("clean","renamed-views")), (name,result)
    assert bool(result["public_differences"]) == (name not in ("original","clean","renamed-views")), name
