"""Replay archived evidence, including SG61's public oracle and log readers."""
from collections import Counter
from contextlib import chdir
from datetime import datetime
import json
from pathlib import Path
import sys
from types import FunctionType

from freeze import ALPHABET, OLD, OUT, SOURCE, digest, manifest

# SG61's readers load the baseline and cases at import time.
sys.path.insert(0, str(Path("old").resolve()))
with chdir("old"):
    from audit import BASELINE, CASES, docs, tests, values
    from inputs import expected, panel

SYMBOLS = "qrcode::alphabet alphanumeric_symbols"
COMPACT = "qrcode::compact punctuation"
EXAMPLES = {i: f"qrcode::regression case_{i}" for i in [37, 38, 39, 40, 42, 43, 44]}
SCORED = 2221


def check_cost():
    paths = [OLD / "regression.rs", Path("compact.rs"), Path("alphabet.rs")]
    sizes = {}
    for short, left, right in [("original", 0, 2), ("seven", 0, 1), ("direct", 1, 2)]:
        record = json.loads((OUT / (short + ".json")).read_text())
        assert record["receipt"] == "deconvolution-density-v2" and record["lang"] == "rust"
        for key, index in [("baseline", left), ("candidate", right)]:
            path = paths[index]
            assert record[key] == str(path)
            raw = path.read_bytes()
            counts = len(raw), len(raw.splitlines()), record[key+"_size"]["tokens"]
            assert sizes.setdefault(index, counts) == counts
        assert record["tokens_removed"] == sizes[left][2] - sizes[right][2]
        assert not record["passed"] and record["verdict"] == "marginal"
    print("bytes, physical lines, leaves", [sizes[i] for i in range(3)], file=sys.stderr)


def check_swap(pair, rows):
    # Exchange positions in the independent alphabet, including any prior append.
    a, b = bytes.fromhex(pair)
    assert a != b and a in ALPHABET and b in ALPHABET
    swapped = ALPHABET.translate(bytes.maketrans(bytes([a, b]), bytes([b, a])))
    oracle = FunctionType(expected.__code__, expected.__globals__ | {"ALPHABET": swapped})
    assert rows[:SCORED] == [oracle(int(v), int(p), bytes.fromhex(data))
                             for v, p, data, _, _ in CASES[:SCORED]], pair
    assert {i for i in range(45) if rows[i] != BASELINE[i]} == {ALPHABET.index(a), ALPHABET.index(b)}


def original_lines(name, documentation):
    # Rustdoc includes line numbers in names. These edits insert one line above three examples.
    if name not in ("identity", "pair") and not name.startswith("swap-"):
        return documentation
    result = documentation.copy()
    for which, line in [("first", 604), ("second", 628), ("second", 641)]:
        prefix = f"src/bits.rs - bits::Bits::push_fnc1_{which}_position"
        result[f"{prefix} (line {line})"] = result.pop(f"{prefix} (line {line+1})")
    return result


def verify():
    assert manifest() == (OUT / "choices.tsv").read_text()
    assert CASES == [list(map(str, row)) for row in panel()]
    assert all(row[3] != "diagnostic" for row in CASES[:SCORED])
    assert all(row[3] == "diagnostic" for row in CASES[SCORED:])
    assert [row[4] for row in CASES[:SCORED]] == BASELINE[:SCORED]
    check_cost()
    plan = [line.split("\t") for line in manifest().splitlines()]
    pairs = [bytes.fromhex(pair) for _, pair, _ in plan if pair != "-"]
    assert len(set(map(frozenset, pairs))) == 45
    assert Counter(b"".join(pairs)) == Counter(ALPHABET*2)
    order = [("before", "-", digest(SOURCE)), *plan, ("after", "-", digest(SOURCE))]
    runs = [line.split() for line in (OUT / "run.log").read_text().splitlines()]
    assert [(n, h) for n, h, _ in runs] == [(n, h) for n, _, h in order]
    times = [datetime.fromisoformat(t) for _, _, t in runs]
    assert times == sorted(times)
    frozen, start, end = [datetime.fromisoformat((OUT / name).read_text().strip())
                          for name in ("frozen", "start", "end")]
    assert frozen <= start <= times[0] <= times[-1] <= end
    assert (end - frozen).total_seconds() <= 1500
    with chdir("old"):
        clean, doc = tests("setup"), docs("setup")
    assert len(clean) == 106 and set(clean.values()) == {"PASS"} and "FAILED" not in doc.values()
    assert tests("setup") == clean and docs("setup") == doc
    all_tests = set(clean) | set(EXAMPLES.values()) | {SYMBOLS, COMPACT}
    summary = {"prior": Counter(), "fresh": Counter()}
    seen = {key: set() for key in summary}
    print("id", "population", "symbols_hex", "original_failed", "docs_failed", "scored_changes",
          "diagnostic_changes", "examples_failed", "compact_failed", "alphabet_failed",
          "first_index", "scored_sha256", sep="\t")
    for name, pair, _ in order:
        results, documentation, rows = tests(name), original_lines(name, docs(name)), values(name)
        assert results.keys() == all_tests and documentation.keys() == doc.keys(), name
        assert all((status == "ignored") == (doc[t] == "ignored") for t, status in documentation.items())
        original = {t: results[t] for t in clean}
        failed = list(original.values()).count("FAIL")
        doc_failed = list(documentation.values()).count("FAILED")
        diffs = {i for i, x in enumerate(rows[:SCORED]) if x != BASELINE[i]}
        diagnostics = sum(x != y for x, y in zip(rows[SCORED:], BASELINE[SCORED:]))
        caught = {i for i, t in EXAMPLES.items() if results[t] == "FAIL"}
        compact, alphabet = results[COMPACT] == "FAIL", results[SYMBOLS] == "FAIL"
        assert caught == (diffs & EXAMPLES.keys()) and compact == bool(caught), name
        assert alphabet == bool(diffs.intersection(range(45))), name
        fingerprint = digest("\n".join(rows[:SCORED]).encode())
        group = "control"
        if pair != "-":
            group = "fresh"
            check_swap(pair, rows)
        elif name in ("before", "after", "identity"):
            assert rows == BASELINE and original == clean and documentation == doc
        elif name == "pair":
            assert diffs == {45} and rows[45] == BASELINE[46] and not diagnostics
        elif name == "wrong":
            with chdir("old"):
                assert original == tests(name) and documentation == docs(name) and rows == values(name)
            assert failed and alphabet
        else:
            group = "prior"
            with chdir("old"):
                assert original == tests(name) and documentation == docs(name) and rows == values(name), name
                prior = tests(name+"-protected")
                assert {t: results[t] for t in prior} == prior
        if group != "control":
            counts = summary[group]
            counts["tried"] += 1
            if failed or doc_failed:
                counts["original"] += 1
            elif not diffs:
                counts["unchanged"] += 1
            elif fingerprint not in seen[group]:
                seen[group].add(fingerprint)
                counts["distinct"] += 1
                counts["examples"] += bool(caught)
                counts["compact"] += compact
                counts["alphabet"] += alphabet
                counts["gained"] += alphabet and not caught
                counts["lost"] += bool(caught) and not alphabet
        print(name, group, pair, failed, doc_failed, len(diffs), diagnostics, len(caught),
              int(compact), int(alphabet), min(diffs, default="-"), fingerprint, sep="\t")
    for group, counts in summary.items():
        print(group, dict(counts), file=sys.stderr)


if __name__ == "__main__":
    verify()
