"""Replay prior outcomes and check every result against the ordered input panel."""
from collections import Counter
from contextlib import chdir
from datetime import datetime
import json
from pathlib import Path
import sys

from cases import ALPHABET, OUT, SOURCE, digest, manifest

# Reuse the exact SG61/62 test parsers, caller observations and input oracle.
with chdir("sg62"):
    from verify import BASELINE, CASES, SCORED, SYMBOLS, docs, expected, original_lines, panel, tests, values

SINGLE = "qrcode::segments singles"
PAIR = "qrcode::segments pairs"


def costs():
    candidate = Path("segments.rs")
    measures = {}
    for key, path in [("original", "sg62/old/out/regression.rs"), ("alphabet", "sg62/alphabet.rs")]:
        result = json.loads((OUT / (key+".json")).read_text())
        assert result["receipt"] == "deconvolution-density-v2" and result["lang"] == "rust"
        assert result["baseline"] == path and result["candidate"] == str(candidate)
        for side in ("baseline", "candidate"):
            source = Path(result[side])
            data = source.read_bytes()
            counts = len(data), len(data.splitlines()), result[side+"_size"]["tokens"]
            assert measures.setdefault(source, counts) == counts
        assert result["verdict"] == "marginal" and not result["passed"]
    size, _, leaves = measures[candidate]
    print("bytes, lines, leaves", measures, "fits budget", size < 1090 and leaves < 349, file=sys.stderr)


def predict(group, mapping, data):
    if group == "single":
        return b"1" if data == b"0" else data
    if group == "long":
        return b"12AC" if data == b"12AB" else data
    source, target = bytes.fromhex(mapping)
    assert source != target and source in ALPHABET and target in ALPHABET
    offset = {"first": 0, "second": 1}[group]
    transformed = bytearray(data)
    for i in range(offset, len(data) - len(data) % 2, 2):
        if data[i] == source:
            transformed[i] = target
    return bytes(transformed)


def plan():
    assert manifest() == (OUT / "choices.tsv").read_text()
    changes = [r.split("\t") for r in manifest().splitlines()]
    first = [pair for name, pair, _ in changes if name.startswith("first-")]
    second = [pair for name, pair, _ in changes if name.startswith("second-")]
    assert first == second and len(first) == 12 and len(set(bytes.fromhex("".join(first)))) == 24
    runs = [("before", "-", digest(SOURCE)), *changes, ("after", "-", digest(SOURCE))]
    log = [r.split() for r in (OUT / "run.log").read_text().splitlines()]
    assert len(log) == len(runs) == 100
    assert [(n, h) for n, h, _ in log] == [(n, h) for n, _, h in runs]
    times = [datetime.fromisoformat(t) for _, _, t in log]
    frozen, start, end = [datetime.fromisoformat((OUT / key).read_text().strip())
                          for key in ("frozen", "start", "end")]
    assert times == sorted(times) and frozen <= start <= times[0] <= times[-1] <= end
    assert (end - frozen).total_seconds() <= 1500
    return runs


def observations(name, mapping, original, doc, prior):
    results, examples, rows = tests(name), docs(name), values(name)
    assert results.keys() == prior.keys() | {SINGLE, PAIR}, name
    original_fail = sum(results[t] == "FAIL" for t in original)
    doc_fail = list(examples.values()).count("FAILED")
    diffs = {i for i in range(SCORED) if rows[i] != BASELINE[i]}
    diagnostics = sum(a != b for a, b in zip(rows[SCORED:], BASELINE[SCORED:]))
    singles = {i for i in diffs if i < 45}
    pairs = {i for i in diffs if 45 <= i < 2070}
    assert (results[SINGLE] == "FAIL") == bool(singles) == (results[SYMBOLS] == "FAIL"), name
    assert (results[PAIR] == "FAIL") == bool(pairs), name
    group = "control"
    if mapping != "-" or name in ("single", "long"):
        kind = name.split("-")[0]
        assert examples.keys() == doc.keys()
        assert all((status == "ignored") == (doc[t] == "ignored") for t, status in examples.items())
        prediction = [expected(int(v), int(p), predict(kind, mapping, bytes.fromhex(data)))
                      for v, p, data, _, _ in CASES[:SCORED]]
        assert rows[:SCORED] == prediction and diagnostics == 0, name
        if mapping != "-":
            group = kind
            assert not singles and len(pairs) == 45
        elif name == "single":
            assert diffs == {0}
        else:
            assert diffs and not singles and not pairs
    else:
        with chdir("sg62"):
            assert {t: results[t] for t in prior} == tests(name), name
            assert examples == docs(name) and rows == values(name), name
        if name in ("before", "after", "identity"):
            assert set(results.values()) == {"PASS"} and rows == BASELINE
            assert original_lines(name, examples) == doc
        elif name == "pair":
            assert diffs == {45} and rows[45] == BASELINE[46]
        elif name == "wrong":
            assert original_fail and singles and pairs
        else:
            group = "earlier"
    fingerprint = digest("\n".join(rows[:SCORED]).encode())
    print(name, group, mapping, original_fail, doc_fail, len(diffs), diagnostics, len(singles),
          len(pairs), int(bool(singles)), int(bool(pairs)), min(diffs, default="-"), fingerprint, sep="\t")
    return group, original_fail + doc_fail, diffs, fingerprint, bool(singles), bool(pairs)


def review():
    costs()
    assert CASES == [list(map(str, row)) for row in panel()]
    assert len(CASES) == len(BASELINE) == 2432 and SCORED == 2221
    assert [row[4] for row in CASES[:SCORED]] == BASELINE[:SCORED]
    assert all(row[3] == "diagnostic" for row in CASES[SCORED:])
    with chdir("sg62"):
        original, doc, prior = tests("setup"), docs("setup"), tests("before")
    assert len(original) == 106 and len(prior) == 115
    assert tests("setup") == original and docs("setup") == doc
    groups = {key: Counter() for key in ("earlier", "first", "second")}
    seen = {key: set() for key in groups}
    print("id", "population", "from_to_hex", "original_failed", "docs_failed", "scored_changes",
          "diagnostic_changes", "single_changes", "pair_changes", "alphabet_failed",
          "pairs_failed", "first_index", "scored_sha256", sep="\t")
    for name, mapping, _ in plan():
        group, caught, diff, fingerprint, single, pair = observations(name, mapping, original, doc, prior)
        if group == "control":
            continue
        tally = groups[group]
        tally["files"] += 1
        tally["all_single"] += single
        tally["all_pair"] += pair
        if caught:
            tally["original"] += 1
        elif not diff:
            tally["unchanged"] += 1
        elif fingerprint not in seen[group]:
            seen[group].add(fingerprint)
            tally["distinct"] += 1
            tally["alphabet"] += single
            tally["pairs"] += pair
            tally["combined"] += single or pair
            tally["additional"] += pair and not single
    for group, counts in groups.items():
        print(group, dict(counts), file=sys.stderr)


if __name__ == "__main__":
    review()
