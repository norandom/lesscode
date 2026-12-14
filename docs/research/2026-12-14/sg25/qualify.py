"""Qualify the frozen SG25 observation and source edits in the isolated crate."""
import hashlib
import itertools
import json
import random
import shutil
import statistics
import subprocess
import time
from pathlib import Path

import observe
import panel
import previous

PAYLOADS = ("", "a", "aa", "a\n", "é")
PAST = ("byte_count", "line_multiplicity", "sink_multiplicity", "finding_order")
NEW = tuple(panel.EDITS)


def random_side(rng):
    return [(rng.choice("xyz"), rng.choice(PAYLOADS)) for _ in range(rng.randrange(4))]


def wire(cases):
    def events(side):
        return [dict(sink=s, payload=p, seq=i) for i, (s, p) in enumerate(side, 1)]
    return "".join(json.dumps([events(a), events(b)])+"\n" for a, b in cases).encode()


def same_lines(case):
    a, b = [set("".join(p for s, p in side if s == "z").splitlines()) for side in case]
    return a == b


def digest(data):
    return hashlib.sha256(data).hexdigest()


def run(name, batch):
    return subprocess.check_output(["./"+name], input=batch)


def observation(cases, clean, traced):
    original = clean.splitlines()
    augmented = traced.splitlines()
    assert len(original) == len(augmented) == len(cases)
    values = []
    for case, expected, actual in zip(cases, original, augmented):
        bit, response = actual.split(b"\t", 1)
        assert bit in (b"0", b"1") and response == expected
        values.append(bit == b"1")
        assert values[-1] == same_lines(case)
    return sum(values)


directed = [
    ([("z", "a\n")], [("z", "a")]),
    ([("z", "a\n")], [("z", "aa")]),
    ([("x", "aa"), ("x", "é")], [("x", "é")]),
    ([("x", ""), ("y", "")], [("y", ""), ("x", "")]),
]
random_cases = []
for seed in range(16500, 16520):
    rng = random.Random(seed)
    random_cases.extend((random_side(rng), random_side(rng)) for _ in range(64))
cases = directed + random_cases
calibration = wire(cases)
original = Path("original.rs").read_text()
pins = json.loads(Path("previous.json").read_text())["variants"]
receipt = {"calibration_sha256": digest(calibration), "source_sha256": {}, "output_sha256": {}}
outputs = {}
for name in ("clean", "observed", "equivalent", *PAST, *NEW):
    source = original
    if name == "observed":
        source = observe.instrument(source)
    else:
        changes = panel.EDITS[name] if name in NEW else previous.EDITS[name]
        for old, new in changes:
            assert source.count(old) == (2 if name == "empty_order_events" else 1)
            source = source.replace(old, new)
    h = digest(source.encode())
    if name in pins:
        assert h == pins[name]["source_sha256"]
    receipt["source_sha256"][name] = h
    Path("src/stream_monitor.rs").write_text(source)
    subprocess.run(["cargo", "nextest", "run", "--locked", "--test", "stream_monitor"], check=True)
    subprocess.run(["cargo", "build", "--locked", "--quiet"], check=True)
    shutil.copy("target/debug/lesscode-core", name)
    outputs[name] = run(name, calibration)
    receipt["output_sha256"][name] = digest(outputs[name])
assert outputs["equivalent"] == outputs["clean"]
receipt["calibration_equal_sets"] = observation(cases, outputs["clean"], outputs["observed"])
histories = [tuple(("z", p) for p in chunks) for n in range(4)
             for chunks in itertools.product(PAYLOADS, repeat=n)]
exhaustive = list(itertools.product(histories, repeat=2))
assert len(exhaustive) == 24336
batch = wire(exhaustive)
receipt["exhaustive_equal_sets"] = observation(exhaustive, run("clean", batch), run("observed", batch))

clean = outputs["clean"].splitlines()
signatures = {}
for name in (*PAST, *NEW):
    edited = outputs[name].splitlines()
    assert len(edited) == len(cases)
    signatures[name] = bytes(a != b for a, b in zip(clean, edited))
batch_counts = [sum(any(signatures[name][i:i+64]) for name in NEW)
                for i in range(len(directed), len(cases), 64)]
receipt["batch_counts"] = batch_counts
receipt["panel"] = {name: dict(directed=list(sig[:4]), hits=sum(sig),
                               signature_sha256=digest(sig)) for name, sig in signatures.items()}
receipt["qualified"] = (all(signatures[n][i] for i, n in enumerate(NEW))
                        and all(signatures[n] != signatures[m]
                                for n in NEW for m in signatures if m != n)
                        and statistics.median(batch_counts) < len(NEW))

batch = wire(random_cases)
expected_outputs = {name: run(name, batch) for name in ("clean", "observed")}
timings = []
for repetition in range(20):
    values = {}
    names = ("clean", "observed") if repetition % 2 == 0 else ("observed", "clean")
    for name in names:
        start = time.perf_counter_ns()
        out = run(name, batch)
        values[name] = time.perf_counter_ns() - start
        assert out == expected_outputs[name]
    timings.append(values)
receipt["timings_ns"] = timings
receipt["extra_bytes_per_call"] = (len(expected_outputs["observed"]) - len(expected_outputs["clean"])) / len(random_cases)
receipt["paired_median_extra_ns_per_call"] = statistics.median(
    (v["observed"]-v["clean"])/len(random_cases) for v in timings)
Path("results/qualification.json").write_text(json.dumps(receipt, indent=2)+"\n")
