"""Offline scorer. Reads only sealed decisions and pinned source edits."""
import hashlib
import json
import random
import re
import statistics
import subprocess
from collections import Counter
from pathlib import Path

from panel import EDITS


def key(word):
    return tuple(tuple(side) for side in word)


def request(word):
    return json.dumps([[{"sink": "xyz"[symbol // 5],
                         "payload": ("", "a", "aa", "a\n", "é")[symbol % 5], "seq": i+1}
                        for i, symbol in enumerate(side)] for side in word])


subprocess.run(["sha256sum", "-c", "results/streams.sha256"], check=True)
rows = [json.loads(line) for line in Path("results/streams.jsonl").read_text().splitlines()]
words = sorted({key(row["word"]) for row in rows})
assert all(len(w) == 2 and all(len(side) <= 3 and all(0 <= v < 15 for v in side)
                               for side in w) for w in words)
batch = ("\n".join(map(request, words)) + "\n").encode()
original = Path("original.rs").read_text()
outputs = {}
qualification = json.loads(Path("qualification.json").read_text())
for name, edits in EDITS.items():
    source = original
    for old, new in edits:
        assert source.count(old) == 1
        source = source.replace(old, new)
    assert hashlib.sha256(source.encode()).hexdigest() == qualification["variants"][name]["source_sha256"]
    Path("src/stream_monitor.rs").write_text(source)
    subprocess.run(["cargo", "nextest", "run", "--locked", "--test", "stream_monitor"], check=True)
    subprocess.run(["cargo", "build", "--locked", "--quiet"], check=True)
    records = subprocess.check_output(["target/debug/lesscode-core"], input=batch).splitlines()
    assert len(records) == len(words)
    outputs[name] = dict(zip(words, records))
assert outputs["equivalent"] == outputs["clean"]
panel = list(EDITS)[3:]
scores = {}
for seed in range(16300, 16320):
    for arm in ("control", "feedback"):
        group = [r for r in rows if (r["seed"], r["arm"]) == (seed, arm)]
        assert [r["charge"] for r in group] == list(range(-1, 65))
        assert [r["word"] for r in group[:2]] == [[[], []], [[1], [1]]]
        counts = Counter(r["kind"] for r in group)
        assert counts["train"] <= (arm == "feedback")
        assert [r["charge"] for r in group if r["kind"] == "z3"] == [33, 49]
        first, tried, cells, parents, solver_words = {}, [], set(), set(), set()
        public = set()
        witness_parent_uses = 0
        changed = 0
        for i, row in enumerate(group):
            w = key(row["word"])
            kind = row["kind"]
            clean = outputs["clean"][w]
            record = outputs["training"][w] if kind == "train" else clean
            assert hashlib.sha256(record).hexdigest() == row["digest"]
            observed = set()
            for s in range(3):
                a, b = [[v % 5 for v in side if v // 5 == s] for side in w]
                observed.add((s, len(a), len(b), b[-1] if b else -1))
            assert observed == set(map(tuple, row["cells"]))
            if row["goal"] is not None:
                assert tuple(row["goal"]) in observed - cells
            if kind == "train":
                assert w == key(group[i-1]["word"]) and not row["admitted"]
                assert any(b == 0 and c and any(r["sink"] == "xyz"[s] for r in json.loads(clean))
                           for s, b, c, _ in observed)
                changed += record != clean
                assert (group[i+1]["kind"] == "follow") == (record != clean)
                continue
            if kind == "follow":
                assert group[i-1]["kind"] == "train" and changed
                prev = key(group[i-1]["word"])
                assert w[0] == prev[0] and w[1][:-1] == prev[1][len(prev[1]) == 3:]
                assert w[1][-1] in prev[1] and w[1][-1]//5 not in {e//5 for e in w[0]}
            if kind in ("mutation", "guided", "z3"):
                parent = key(row["parent"])
                assert parent in parents
                witness_parent_uses += parent in solver_words
            if kind == "z3":
                prefix = Path("results/queries") / f"{seed}-{arm}-{row['charge']}"
                answer = prefix.with_suffix(".out").read_text()
                rerun = subprocess.check_output(["z3/usr/bin/z3", "-T:5",
                                                 str(prefix.with_suffix(".smt2"))], text=True)
                assert answer == rerun and answer.splitlines()[0] == "sat"
                model = dict(re.findall(r"\((v\d+) (\d+)\)", answer))
                values = [int(model[f"v{j}"]) for j in range(6)]
                decoded = tuple(tuple(x-1 for x in side if x) for side in (values[:3], values[3:]))
                assert decoded == w
                solver_words.add(w)
            feedback = {(r["sink"], r["kind"]) for r in json.loads(clean)}
            assert row["admitted"] == bool(i < 2 or observed-cells or feedback-public)
            if row["admitted"]:
                parents.add(w)
            cells.update(observed)
            public.update(feedback)
            tried.append(w)
            for name in panel:
                if outputs[name][w] != clean:
                    first.setdefault(name, max(0, row["charge"]))
        scores[seed, arm] = dict(first=first, cells=len(cells), duplicates=len(tried)-len(set(tried)),
                                 training=counts["train"], changed=changed, clean=len(tried),
                                 z3=counts["z3"], witness_parent_uses=witness_parent_uses)
assert len(rows) == 2640
diffs = [25 * (len(scores[s,"feedback"]["first"]) - len(scores[s,"control"]["first"]))
         for s in range(16300, 16320)]
rng = random.Random(163)
samples = sorted(statistics.mean(rng.choices(diffs, k=20)) for _ in range(10000))
summary = dict(distinct_pairs=len(words), deltas=diffs, gain_points=statistics.mean(diffs),
               interval=[samples[249], samples[9749]],
               passes=statistics.mean(diffs) >= 10 and samples[249] > 0)
for arm in ("control","feedback"):
    ss = [v for (s,a),v in scores.items() if a == arm]
    summary[arm] = {
        "hits": {n: sum(n in x["first"] for x in ss) for n in panel},
        "median_first_when_hit": {n: statistics.median(v) if v else None for n in panel
                                 for v in [[x["first"][n] for x in ss if n in x["first"]]]},
        "total": {k: sum(x[k] for x in ss) for k in ("z3","training","changed","clean","duplicates","witness_parent_uses")},
        "median_cells": statistics.median(x["cells"] for x in ss),
    }
Path("results/per-seed.json").write_text(json.dumps({f"{s}-{a}": v for (s,a),v in scores.items()}, indent=2)+"\n")
Path("results/summary.json").write_text(json.dumps(summary, indent=2)+"\n")
