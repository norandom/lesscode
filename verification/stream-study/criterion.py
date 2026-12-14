"""Declared proof and concrete replay, bound to the committed worker sources."""
from pathlib import Path
import hashlib
import itertools
import gzip
import json
import os
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ["RUNNER_TEMP"])/"stream-study"
OUT = ROOT/"evidence"
arm = sys.argv[1] if len(sys.argv)>1 else "candidate"
assert arm in ("candidate","adverse")
pins = json.loads((ROOT/"lifecycle-pins.json").read_text())
actual = hashlib.sha256(Path("src/stream_monitor.rs").read_text().encode()).hexdigest()
assert actual == pins[arm]
for path in ("src/main.rs","src/lib.rs","Cargo.lock","Cargo.toml"):
    assert hashlib.sha256(Path(path).read_text().encode()).hexdigest() == pins[path]
ext = ".exe" if os.name=="nt" else ""
answer = subprocess.check_output([ROOT/"solver/bin"/("z3"+ext),"-T:10",HERE/f"{arm}-fold.smt2"],text=True).strip()
subprocess.run(["cargo","build","--locked","--quiet"],check=True)
paths = [ROOT/"lifecycle"/("baseline"+ext),Path("target/debug").resolve()/("lesscode-core"+ext)]
def run(exe,data):
    return subprocess.check_output([exe],input=data).splitlines()
def request(w):
    payloads=("","a","aa","a\n","é")
    return json.dumps([[dict(sink="xyz"[v//5],payload=payloads[v%5],seq=i) for i,v in enumerate(side,1)] for side in w])
words={tuple(map(tuple,w)) for w in json.loads(gzip.decompress((HERE/"archived-pairs.json.gz").read_bytes()))}
histories=[h for n in range(4) for h in itertools.product(range(10,15),repeat=n)]
words.update(itertools.product(histories,repeat=2))
assert len(words)==26584
batch=("\n".join(map(request,sorted(words)))+"\n").encode()
base,edit=[run(path,batch) for path in paths]
assert len(base)==len(edit)==26584
differences=sum(a!=b for a,b in zip(base,edit))
assert hashlib.sha256(b"\n".join(base)).hexdigest()=="0db88b01a9ccbdead9c0883da4917ab7ac57a18537fffd525f2c3c872b94b0c6"
result=dict(answer=answer,source=actual,comparisons=len(words),differences=differences)
if arm=="adverse":
    match=re.fullmatch(r"sat\s+\(\(swap (true|false)\)\)",answer)
    assert match and differences==13903
    witness=request([[],[1,3] if match[1]=="true" else [3,1]])
    original,changed=[json.loads(run(path,(witness+"\n").encode())[0]) for path in paths]
    assert original!=changed
    result.update(witness=json.loads(witness),baseline=original,adverse=changed)
else:
    assert answer=="unsat" and differences==0
(OUT/f"lifecycle-{arm}-proof.json").write_text(json.dumps(result,indent=2))
sys.exit(int(arm=="adverse"))
