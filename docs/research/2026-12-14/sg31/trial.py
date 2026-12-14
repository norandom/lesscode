"""Run inside the frozen SG20 container, using the SG28 specimen."""
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess as sp
from derive import derive, query, split

root = Path("/trial")
crate = root/"src"
module = crate/"src/stream_monitor.rs"
out = root/"results/sg31"
out.mkdir()
original = module.read_text()
sp.run(["python3", root/"refactor.py"], cwd=crate, check=True)
clean = module.read_text()
assert hashlib.sha256(original.encode()).hexdigest() == "727644d858d6bce601edf004647987c4bf953baf2e0e4db3cb4de948997704f0"
assert hashlib.sha256(clean.encode()).hexdigest() == "cca09ad03dd403604df08c887181526f9b8d4136b68391359057550d989f2dab"
layouts = {}
for name, text in [("vectors", original), ("strings", clean)]:
    prefix, _, suffix = split(text)
    layouts[name] = (prefix, suffix)


def edit(old, new):
    assert clean.count(old) == 1
    return clean.replace(old, new)


variants = {
    "original": original, "clean": clean,
    "prepend-left": edit(".0.push_str(&", ".0.insert_str(0, &"),
    "prepend-right": edit(".1.push_str(&", ".1.insert_str(0, &"),
    "slot": edit(".1.push_str(&", ".0.push_str(&"),
    "unsupported-index": edit(".1.push_str(&", ".1.insert_str(1, &"),
    "outside": edit("if base_lines != cand_lines", "if base_lines == cand_lines"),
}
summary = {}
for name, text in variants.items():
    module.write_text(text)
    try:
        folds = derive(text, layouts)
    except ValueError as exc:
        assert name in ("outside", "unsupported-index")
        summary[name] = {"refusal": str(exc)}
        continue
    if name in ("original", "clean"):
        with (out/f"{name}.tests").open("w") as log:
            sp.run(["cargo","nextest","run","--locked","--offline","--test","stream_monitor"],
                   cwd=crate, stdout=log, stderr=sp.STDOUT, check=True)
    sp.run(["cargo", "build", "--locked", "--offline", "--quiet"], cwd=crate, check=True)
    binary = root/name
    shutil.copy(crate/"target/debug/lesscode-core", binary)
    reference = derive(original, layouts)
    def solve(concrete):
        kind = "witness" if concrete else "general"
        path = out/f"{name}-{kind}.smt2"
        path.write_text(query(reference, folds, concrete))
        result = sp.check_output([root/"solver/usr/bin/z3", "-T:10", path], text=True)
        path.with_suffix(".out").write_text(result)
        return result
    answer = solve(False).strip()
    summary[name] = {"operations": [asdict(f) for f in folds], "answer": answer}
    if name in ("original", "clean"):
        assert answer == "unsat"
        continue
    assert answer == "sat"
    result = solve(True)
    assert result.splitlines()[0] == "sat"
    values = dict(re.findall(r'\((\w+) (true|false|"[ab]")\)', result))
    assert len(values) == 12
    word = []
    for side in ("baseline", "candidate"):
        keys = [side+str(i) for i in range(3)]
        word.append([dict(sink="x", payload=json.loads(values["p"+k]), seq=i)
                     for i,k in enumerate(keys,1) if values[k]=="true"])
    def replay(exe):
        return json.loads(sp.check_output([exe], input=(json.dumps(word)+"\n").encode()))
    before, after = replay(root/"original"), replay(binary)
    assert before != after
    summary[name].update(witness=word, original=before, changed=after)
assert len(summary)==7
(out/"results.json").write_text(json.dumps(summary, indent=2)+"\n")
