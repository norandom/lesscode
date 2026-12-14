"""Run inside the frozen Linux image, from a disposable Cargo package."""
import hashlib
import json
import random
import statistics
import subprocess
from pathlib import Path

from panel import EDITS


def events(pairs):
    return [dict(sink=s, payload=p, seq=i) for i, (s, p) in enumerate(pairs, 1)]


def side(rng):
    return [(rng.choice("xyz"), rng.choice(["", "a", "aa", "a\n", "é"]))
            for _ in range(rng.randrange(4))]


directed = [
    ([("x", "a"), ("x", "é")], [("x", "a")]),
    ([("z", "a\n"), ("z", "a\n")], [("z", "a\n")]),
    ([("x", ""), ("x", "")], [("x", "")]),
    ([("x", "a"), ("y", "a")], []),
]
cases = list(directed)
for seed in range(16200, 16220):
    rng = random.Random(seed)
    cases.extend((side(rng), side(rng)) for _ in range(64))
words = "".join(json.dumps([events(a), events(b)]) + "\n" for a, b in cases)
original = Path("original.rs").read_text()
outputs = {}
receipt = {"input_sha256": hashlib.sha256(words.encode()).hexdigest(), "variants": {}}
for name, edits in EDITS.items():
    source = original
    for old, new in edits:
        assert source.count(old) == 1
        source = source.replace(old, new)
    Path("src/stream_monitor.rs").write_text(source)
    subprocess.run(["cargo", "nextest", "run", "--locked", "--test", "stream_monitor"], check=True)
    subprocess.run(["cargo", "build", "--locked", "--quiet"], check=True)
    out = subprocess.check_output(["target/debug/lesscode-core"], input=words.encode())
    outputs[name] = out.splitlines()
    assert len(outputs[name]) == len(cases)
    receipt["variants"][name] = {
        "source_sha256": hashlib.sha256(source.encode()).hexdigest(),
        "output_sha256": hashlib.sha256(out).hexdigest(),
    }
hits = {n: [x != y for x, y in zip(outputs["clean"], rows)] for n, rows in outputs.items()}
panel = list(EDITS)[3:]
counts = [sum(any(hits[n][i:i+64]) for n in panel) for i in range(4, len(cases), 64)]
receipt.update(random_batch_counts=counts, median=statistics.median(counts),
               differing_records={n: sum(h) for n, h in hits.items()},
               directed={n: hits[n][:4] for n in panel})
receipt["qualified"] = (not any(hits["equivalent"]) and any(hits["training"])
                        and all(hits[n][i] for i, n in enumerate(panel))
                        and len({tuple(hits[n]) for n in panel}) == len(panel)
                        and receipt["median"] < len(panel))
print(json.dumps(receipt, indent=2))
