"""Offline scorer. Rebuild and replay the compiled adapter against each frozen edit."""
import hashlib
import itertools
import json
import os
from pathlib import Path
import subprocess
from variants import EDITS

trial = Path("/trial")
out = trial / "results"
streams = out / "streams.jsonl"
source = trial / "src"
digest = lambda data: hashlib.sha256(data).hexdigest()
sealed = digest(streams.read_bytes())
(out/"stream.sha256").write_text(sealed+"\n")
words = set()
online = {}
for row in map(json.loads, streams.read_text().splitlines()):
    w = row["word"]
    assert online.setdefault(w,row["record"]) == row["record"]
    words.add(w)
# Independent enumeration of observable prefixes for the public five-event alphabet.
# Pad terminal histories to fixed length. All proposed full words are also replayed.
for n in [3,7]:
    for k in range(n):
        for prefix in itertools.product("12",repeat=k):
            for stop in "034":
                words.add(("".join(prefix)+stop).ljust(n,"0"))
    words.update("".join(p) for p in itertools.product("12",repeat=n))
words = sorted(words)
cases = [dict(id=w,replies=list(map(int,w))) for w in words]
(trial/"cases.json").write_text(json.dumps(cases))
originals = {p:(source/p).read_text() for p,_,_ in EDITS.values()}
baseline = {}
fingerprints = {}
examples = {}
try:
    for variant in ["clean", *EDITS]:
        if variant != "clean":
            path, old, new = EDITS[variant]
            assert originals[path].count(old) == 1, (variant,path)
            (source/path).write_text(originals[path].replace(old,new))
        with (out/f"replay-{variant}.log").open("w") as log:
            subprocess.run(["cargo","nextest","run","--locked","--manifest-path",
                str(source/"tools/guide-optimizer/Cargo.toml"),"--run-ignored","only","-E",
                "test(=adapter::trials::histories_through_the_adapter)"], check=True,
                env={**os.environ,"HISTORY_IN":"/trial/cases.json","HISTORY_OUT":"/trial/reports.json"},
                stdout=log,stderr=subprocess.STDOUT,timeout=600)
        rows=json.loads((trial/"reports.json").read_bytes())["reports"]
        assert [x["id"] for x in rows] == words
        hashes={}
        for x in rows:
            w, value=x["id"],x["value"]
            hashes[w]=digest(json.dumps(value,ensure_ascii=False,separators=(",",":")).encode())
            if variant=="clean":
                baseline[w]=value
            elif value!=baseline[w] and variant not in examples:
                examples[variant]=dict(word=w,clean=baseline[w],changed=value)
        if variant=="clean":
            assert all(hashes[w]==h for w,h in online.items())
        if variant=="equivalent":
            assert hashes==fingerprints["clean"]
        fingerprints[variant]=hashes
        if variant!="clean":
            (source/path).write_text(originals[path])
        print(variant,len(rows),flush=True)
finally:
    for p,s in originals.items():
        (source/p).write_text(s)
assert digest(streams.read_bytes())==sealed
(out/"offline.json").write_text(json.dumps(fingerprints,sort_keys=True,separators=(",",":")))
(out/"examples.json").write_text(json.dumps(examples,indent=2))
