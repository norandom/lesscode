"""Declared, source-bound check for the specific per-sink accumulation change."""
import hashlib
import itertools
import json
from pathlib import Path
import re
import subprocess

root = Path("/trial")
results = root/"results"
source = Path("src/stream_monitor.rs").read_bytes()
dig = hashlib.sha256(source).hexdigest()
pins = json.loads((root/"source-pins.json").read_text())
arm, = [name for name in ("candidate","adverse") if dig == pins[name]]
out = results/(arm+"-proof")
out.mkdir(exist_ok=True)
for path in ("src/lib.rs","src/main.rs","Cargo.toml","Cargo.lock"):
    assert Path(path).read_bytes() == subprocess.check_output(["git","-C","/trial/src","show","main:"+path])
assert hashlib.sha256((root/"original").read_bytes()).hexdigest() == pins["baseline_binary"]
subprocess.run(["cargo","build","--locked","--quiet"],check=True)
binary = str(Path("target/debug/lesscode-core").resolve())
# One arbitrary sink projection. Presence is independent of empty payloads.
terms = ["(set-logic ALL)"]
def concat(parts):
    return "(str.++ " + " ".join(parts) + ")" if parts else '""'

for side in ("a","b"):
    parts = []
    acc = '""'
    present = "false"
    for i in range(3):
        hit, payload = f"{side}{i}",f"p{side}{i}"
        terms += [f"(declare-const {hit} Bool)",f"(declare-const {payload} String)"]
        parts.append(f'(ite {hit} {payload} "")')
        joined = concat([payload,acc]) if side == "b" and arm=="adverse" else concat([acc,payload])
        acc = f"(ite {hit} {joined} {acc})"
        present = f"(ite {hit} true {present})"
    terms += [f"(define-fun ref_{side} () String {concat(parts)})",f"(define-fun edit_{side} () String {acc})",
              f"(define-fun has_{side} () Bool {present})"]
terms += ["(assert (or (distinct ref_a edit_a) (distinct ref_b edit_b) "
          "(distinct (or a0 a1 a2 b0 b1 b2) (or has_a has_b))))"]
if arm=="adverse":
    # Constrain the witness to concrete SG22 payloads. Z3 chooses their order.
    terms += ['(declare-const swap Bool)', '(assert (and (not a0) (not a1) (not a2) b0 b1 (not b2)))',
              '(define-fun nl () String (str.++ "a" (str.from_code 10)))',
              '(assert (= pb0 (ite swap "a" nl)))','(assert (= pb1 (ite swap nl "a")))']
terms += ["(check-sat)"]
if arm=="adverse":
    terms += ["(get-value (swap))"]
query = out/"fold.smt2"
query.write_text("\n".join(terms)+"\n")
answer = subprocess.check_output(["/trial/solver/usr/bin/z3","-T:10",str(query)],text=True)
(out/"fold.out").write_text(answer)
words = {tuple(map(tuple,r["word"])) for r in map(json.loads,(results/"streams.jsonl").read_text().splitlines())}
histories = [w for n in range(4) for w in itertools.product(range(10,15),repeat=n)]
words.update(itertools.product(histories,repeat=2))
words = sorted(words)
payloads = ("","a","aa","a\n","é")
def wire(word):
    return json.dumps([[dict(sink="xyz"[e//5],payload=payloads[e%5],seq=i)
                        for i,e in enumerate(side,1)] for side in word])
batch = ("\n".join(map(wire,words))+"\n").encode()
def run(path,data):
    return subprocess.check_output([path],input=data).splitlines()
base = run("/trial/original",batch)
edit = run(binary,batch)
assert len(base)==len(edit)==len(words)==26584
difference = sum(a!=b for a,b in zip(base,edit))
record = dict(source_sha256=dig, pairs=len(words), differences=difference,
              inputs_sha256=hashlib.sha256(batch).hexdigest(),
              base_sha256=hashlib.sha256(b"\n".join(base)).hexdigest(),
              edit_sha256=hashlib.sha256(b"\n".join(edit)).hexdigest())
if arm=="adverse":
    match = re.fullmatch(r"sat\s+\(\(swap (true|false)\)\)\s*",answer)
    assert match
    word = [[],[1,3] if match[1]=="true" else [3,1]]
    witness = wire(word)
    original,changed = [json.loads(run(path,(witness+"\n").encode())[0]) for path in ("/trial/original",binary)]
    assert original != changed and difference > 0
    record.update(witness=json.loads(witness),baseline=original,adverse=changed)
else:
    assert answer.strip()=="unsat" and difference==0
(out/"evidence.json").write_text(json.dumps(record,indent=2)+"\n")
print(arm,answer.rstrip(),difference,"public differences")
raise SystemExit(arm=="adverse")
