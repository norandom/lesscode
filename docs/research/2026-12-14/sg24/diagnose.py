"""Diagnose collisions in SG23's observations using the compiled SG22 panel."""
import hashlib
import itertools
import json
import subprocess
from collections import defaultdict
from pathlib import Path

from panel import EDITS

PAYLOADS = ("", "a", "aa", "a\n", "é")
SINKS = "xyz"
NAMES = ("clean", "equivalent", "line_multiplicity")
PARTITIONS = ("original", "line_counts", "distinct_counts", "identity")


def wire(word):
    return [[dict(seq=i, sink=SINKS[v // 5], payload=PAYLOADS[v % 5])
             for i, v in enumerate(side, 1)] for side in word]


def execute(binary, inputs):
    batch = "\n".join(json.dumps(value) for value in inputs) + "\n"
    out = subprocess.check_output([binary], input=batch.encode()).splitlines()
    assert len(out) == len(inputs)
    return out


def partition_summary(groups, labels, outputs):
    mixed = []
    positives_in_mixed = 0
    candidates = []
    for group in groups.values():
        hits = [w for w in group if labels[w]]
        misses = [w for w in group if not labels[w]]
        if hits and misses:
            mixed.append(len(group))
            positives_in_mixed += len(hits)
            def order(w):
                return sum(map(len, w)), w
            yes, no = min(hits, key=order), min(misses, key=order)
            candidates.append((order(yes)[0] + order(no)[0], yes, no))
    summary = dict(classes=len(groups), mixed=len(mixed), inputs_in_mixed=sum(mixed),
                   positives_in_mixed=positives_in_mixed)
    if candidates:
        _, yes, no = min(candidates)
        summary["witness"] = {
            label: {"input": wire(w), "clean": json.loads(outputs["clean"][w]),
                    "edited": json.loads(outputs["line_multiplicity"][w])}
            for label, w in (("positive", yes), ("negative", no))}
    return summary


def diagnose(words, outputs, counts):
    labels = {}
    groups = {name: defaultdict(list) for name in PARTITIONS}
    for w in words:
        base, cand = w
        cells = []
        for s in range(3):
            bs, cs = [[v % 5 for v in side if v // 5 == s] for side in w]
            cells.append((s, len(bs), len(cs), cs[-1] if cs else -1))
        clean = outputs["clean"][w]
        kinds = frozenset((r["sink"], r["kind"]) for r in json.loads(clean))
        labels[w] = clean != outputs["line_multiplicity"][w]
        original = (tuple(cells), kinds)
        lines_b, unique_b = counts[tuple(e for e in base if e >= 10)]
        lines_c, unique_c = counts[tuple(e for e in cand if e >= 10)]
        lines = (original, lines_b, lines_c)
        keys = (original, lines, (lines, unique_b, unique_c), w)
        for name, k in zip(PARTITIONS, keys):
            groups[name][k].append(w)
    result = {k: partition_summary(v, labels, outputs) for k, v in groups.items()}
    assert result["identity"]["classes"] == len(words) and result["identity"]["mixed"] == 0
    return dict(pairs=len(words), positives=sum(labels.values()), partitions=result)


root = Path("results")
assert hashlib.sha256((root/"streams.jsonl").read_bytes()).hexdigest() == (
    "63ad469d28d9f3fe9018e984bb67c0f0e91d9a7f2ac64f4b3c4f6dfa7aff3164")
archive = [json.loads(row) for row in (root/"streams.jsonl").read_text().splitlines()]
archived = {tuple(map(tuple, row["word"])) for row in archive}
histories = [w for n in range(4) for w in itertools.product(range(10, 15), repeat=n)]
exhaustive = set(itertools.product(histories, repeat=2))
assert (len(archived), len(histories), len(exhaustive)) == (2420, 156, 24336)
words = sorted(archived | exhaustive)
inputs = [wire(w) for w in words]
source = Path("original.rs").read_text()
pins = json.loads(Path("qualification.json").read_text())["variants"]
outputs, hashes = {}, {}
for name in NAMES:
    variant = source
    for old, new in EDITS[name]:
        assert variant.count(old) == 1
        variant = variant.replace(old, new)
    assert hashlib.sha256(variant.encode()).hexdigest() == pins[name]["source_sha256"]
    Path("src/stream_monitor.rs").write_text(variant)
    subprocess.run(["cargo", "nextest", "run", "--locked", "--test", "stream_monitor"], check=True)
    subprocess.run(["cargo", "build", "--locked", "--bins"], check=True)
    records = execute("target/debug/lesscode-core", inputs)
    assert records == execute("target/debug/lesscode-core", inputs[::-1])[::-1]
    hashes[name] = hashlib.sha256(b"\n".join(records) + b"\n").hexdigest()
    outputs[name] = dict(zip(words, records))
assert outputs["clean"] == outputs["equivalent"]
checked_rows = 0
for row in archive:
    w = tuple(map(tuple, row["word"]))
    if row["kind"] != "train":
        assert hashlib.sha256(outputs["clean"][w]).hexdigest() == row["digest"]
        checked_rows += 1
    expected = []
    for s in range(3):
        base, cand = [[v % 5 for v in side if v//5 == s] for side in w]
        expected.append([s, len(base), len(cand), cand[-1] if cand else -1])
    assert expected == row["cells"]
chunks = [[PAYLOADS[e % 5] for e in w] for w in histories]
native = execute("target/debug/lines", chunks)
counts = {}
for history, parts, record in zip(histories, chunks, native):
    lines = "".join(parts).splitlines()
    values = (len(lines), len(set(lines)))
    assert tuple(map(int, record.split())) == values
    counts[history] = values
summary = dict(archived_clean_rows=checked_rows, checked_cell_rows=len(archive),
               validated_line_histories=len(counts), unique_pairs=len(words), output_sha256=hashes,
               archive=diagnose(sorted(archived), outputs, counts),
               exhaustive_z=diagnose(sorted(exhaustive), outputs, counts))
(root/"diagnosis.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False)+"\n")
