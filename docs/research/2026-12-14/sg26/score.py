"""Score sealed SG26 proposals on uninstrumented Rust binaries."""
import hashlib
import json
import random
import re
import statistics
import subprocess
from collections import defaultdict
from pathlib import Path

from panel import EDITS
from previous import EDITS as PREVIOUS

PAYLOADS = ("", "a", "aa", "a\n", "é")
PANEL = list(EDITS)
results = Path("results")
subprocess.run(["sha256sum", "-c", "results/streams.sha256"], check=True)
rows = [json.loads(line) for line in (results/"streams.jsonl").read_text().splitlines()]
timings = [json.loads(line) for line in (results/"timings.jsonl").read_text().splitlines()]
assert len(rows) == len(timings) == 2640


def key(word):
    return tuple(map(tuple, word))


def wire(word):
    return [[dict(seq=i, sink="xyz"[v//5], payload=PAYLOADS[v%5]) for i,v in enumerate(side, 1)]
            for side in word]


words = sorted({key(row["word"]) for row in rows})
assert all(len(w) == 2 and all(len(side) <= 3 and all(0 <= v < 15 for v in side)
                               for side in w) for w in words)
batch = "".join(json.dumps(wire(w))+"\n" for w in words).encode()
outputs = {}
pins = json.loads(Path("qualification.json").read_text())["source_sha256"]
for name in ["clean", "equivalent", *PANEL]:
    source = Path("original.rs").read_text()
    edits = EDITS[name] if name in PANEL else PREVIOUS[name]
    for old,new in edits:
        assert source.count(old) == (2 if name=="empty_order_events" else 1)
        source = source.replace(old,new)
    assert hashlib.sha256(source.encode()).hexdigest() == pins[name]
    Path("src/stream_monitor.rs").write_text(source)
    subprocess.run(["cargo","nextest","run","--locked","--test","stream_monitor"],check=True)
    subprocess.run(["cargo","build","--locked","--quiet"],check=True)
    out = subprocess.check_output(["target/debug/lesscode-core"],input=batch).splitlines()
    assert len(out) == len(words)
    outputs[name] = dict(zip(words,out))
assert outputs["equivalent"] == outputs["clean"]
groups = defaultdict(list)
for row, timing in zip(rows,timings):
    assert [row["seed"], row["arm"], row["charge"]] == timing[:3]
    groups[row["seed"],row["arm"]].append((row,timing[3]))
scores = {}
for (seed,arm), entries in groups.items():
    assert [r["charge"] for r,t in entries] == list(range(-1,65))
    assert [r["word"] for r,t in entries[:2]] == [[[],[]],[[1],[1]]]
    assert [r["charge"] for r,t in entries if r["kind"]=="z3"] == [33,49]
    times = [t for r,t in entries]
    assert times == sorted(times) and times[0] > 0
    cells, findings, line_keys, parents, tried, solver_words = (set() for _ in range(6))
    extra = reuse = 0
    first = {}
    for r,elapsed in entries:
        w = key(r["word"])
        clean = outputs["clean"][w]
        assert hashlib.sha256(clean).hexdigest() == r["digest"]
        obs = set()
        for s in range(3):
            a,b = [[v%5 for v in side if v//5 == s] for side in w]
            obs.add((s,len(a),len(b),b[-1] if b else -1))
        assert obs == set(map(tuple,r["cells"]))
        if r["goal"] is not None:
            assert tuple(r["goal"]) in obs-cells
        if r["kind"] != "start":
            parent = key(r["parent"])
            assert parent in parents
            reuse += parent in solver_words
        if r["kind"]=="z3":
            path = results/"queries"/f"{seed}-{arm}-{r['charge']}"
            out = subprocess.check_output(["z3/usr/bin/z3","-T:5",str(path.with_suffix(".smt2"))],text=True)
            assert out == path.with_suffix(".out").read_text() and out.splitlines()[0]=="sat"
            model = dict(re.findall(r"\((v\d+) (\d+)\)",out))
            vs = [int(model[f"v{i}"]) for i in range(6)]
            assert key([[v-1 for v in side if v] for side in (vs[:3],vs[3:])]) == w
            solver_words.add(w)
        public = {(item["sink"],item["kind"]) for item in json.loads(clean)}
        ordinary = r["charge"] < 1 or bool(obs-cells or public-findings)
        lhs,rhs = [set("".join(PAYLOADS[v%5] for v in side if v//5==2).splitlines()) for side in w]
        bit = lhs == rhs
        assert r["bit"] == (bit if arm == "line_set" else None)
        line_key = (next(c for c in obs if c[0]==2),bit)
        added = arm=="line_set" and not ordinary and line_key not in line_keys
        assert r["admitted"] == (ordinary or added)
        extra += added
        if r["admitted"]:
            parents.add(w)
        cells.update(obs)
        findings.update(public)
        line_keys.add(line_key)
        tried.add(w)
        for n in PANEL:
            if outputs[n][w] != clean:
                first.setdefault(n,dict(charge=max(0,r["charge"]),elapsed_ns=elapsed))
    scores[seed,arm] = dict(first=first,extra=extra,cells=len(cells),line_keys=len(line_keys),
                            duplicates=len(entries)-len(tried),solver_parent_uses=reuse,elapsed_ns=times[-1])
seeds = range(16600,16620)
assert set(groups) == {(s,a) for s in seeds for a in ("control","line_set")}
delta = [25*(len(scores[s,"line_set"]["first"])-len(scores[s,"control"]["first"])) for s in seeds]
rng = random.Random(166)
boot = sorted(statistics.mean(rng.choices(delta,k=20)) for _ in range(10000))
summary = dict(pairs=len(words), deltas=delta, gain_points=statistics.mean(delta),
               interval_points=[boot[249],boot[9749]],passes=statistics.mean(delta)>=10 and boot[249]>0)
for arm in ("control","line_set"):
    ss = [scores[s,arm] for s in seeds]
    summary[arm] = dict(detections={n:sum(n in x["first"] for x in ss) for n in PANEL},
                        extra_admissions=sum(x["extra"] for x in ss),
                        extra_admission_seeds=sum(x["extra"]>0 for x in ss),
                        duplicates=sum(x["duplicates"] for x in ss),
                        solver_parent_uses=sum(x["solver_parent_uses"] for x in ss),
                        median_cells=statistics.median(x["cells"] for x in ss),
                        median_elapsed_ms=statistics.median(x["elapsed_ns"]/1e6 for x in ss))
summary["median_paired_extra_ms"] = statistics.median(
    (scores[s,"line_set"]["elapsed_ns"]-scores[s,"control"]["elapsed_ns"])/1e6 for s in seeds)
(results/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
(results/"per-seed.json").write_text(json.dumps({f"{s}-{a}":v for (s,a),v in scores.items()},indent=2)+"\n")
