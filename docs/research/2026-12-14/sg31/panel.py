"""Validate Z3's grounded fold predictions against compiled JSON findings."""
from itertools import product
import json
from pathlib import Path
import subprocess as sp
from derive import Fold, encode

root = Path("/trial")
out = root/"results/sg31"
records = json.loads((out/"results.json").read_text())
histories = [h for n in range(4) for h in product(("", "a", "b"), repeat=n)]
pairs = list(product(histories, repeat=2))
assert len(pairs) == 1600


def events(payloads):
    return [dict(sink="x", seq=i, payload=p) for i,p in enumerate(payloads,1)]


def responses(name, pairs):
    batch = "".join(json.dumps([events(a), events(b)])+"\n" for a,b in pairs)
    rows = sp.check_output([root/name], input=batch.encode()).splitlines()
    assert len(rows) == len(pairs)
    return rows


def grounded(folds):
    args = [side+str(i) for side in ("baseline","candidate") for i in range(3)]
    signature = " ".join(f"({k} Bool) (p{k} String)" for k in args)
    lines = ["(set-logic ALL)"]
    for i, term in enumerate(encode(folds)):
        sort = "Bool" if i==0 else "String"
        lines.append(f"(define-fun f{i} ({signature}) {sort} {term})")
    for pair in pairs:
        values = " ".join("true "+json.dumps(h[i]) if i<len(h) else 'false ""'
                          for h in pair for i in range(3))
        lines.extend(f"(simplify (f{i} {values}))" for i in range(3))
    answers = sp.check_output([root/"solver/usr/bin/z3", "-in", "-T:30"],
                              input="\n".join(lines), text=True).splitlines()
    assert len(answers) == 3*len(pairs)
    predicted = []
    for i in range(len(pairs)):
        present, a, b = map(json.loads, answers[3*i:3*i+3])
        assert present == any(pairs[i])
        predicted.append(([a],[b]) if present else ([],[]))
    return responses("original", predicted)


scores = {}
for name, record in records.items():
    if "operations" not in record:
        continue
    predictions = grounded([Fold(**op) for op in record["operations"]])
    actual = responses(name, pairs)
    scores[name] = sum(a!=b for a,b in zip(predictions,actual))
    assert scores[name] == 0
    if name == "clean":
        wrong = responses("prepend-right", pairs)
        scores["append-model-on-right-prepend"] = sum(a!=b for a,b in zip(predictions,wrong))
        assert scores["append-model-on-right-prepend"] > 0
(out/"panel.json").write_text(json.dumps(scores,indent=2)+"\n")
