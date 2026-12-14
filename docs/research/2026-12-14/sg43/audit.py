"""Offline scorer. No Python process participates in JVM execution or publication."""
import hashlib
from itertools import product
import json
from pathlib import Path
import sys

assert __debug__
evidence_dir = Path(sys.argv[1])
results = evidence_dir / "results"
events = ("hasNext", "close", "next")
outcomes = ("false", "true", "closed", "oak", "elm", "throws:NoSuchElementException")


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def trace(path, side):
    lines = (path / f"{side}.tsv").read_text().splitlines()
    records = {}
    for line in lines:
        key, event, result, count = line.split("\t")
        records.setdefault(key, []).append((event, result, int(count)))
    words = [w for n in range(5) for w in product(events, repeat=n)]
    assert len(records) == 121
    for word in words:
        start, *steps = records[",".join(word) or "root"]
        assert start == ("start", "start", 0)
        assert tuple(s[0] for s in steps) == word
    encoded = []
    for key in (path / "words").read_text().splitlines():
        value = 0
        for _, result, count in records[key][1:]:
            assert 0 <= count <= 2
            value = value * 32 + 4 * outcomes.index(result) + count
        encoded.append(value)
    assert len(encoded) == 121
    assert encoded == list(map(int, (path / f"{side}.out").read_text().splitlines()))
    return records


def published(folder, selection):
    bundle = folder / "bundle"
    verdict = read(bundle / "verdict.json")
    assert verdict["result"] == "accepted"
    assert selection == dict(verdict["binding"], verdict=sha(bundle / "verdict.json"))
    assert selection["manifest"] == sha(bundle / "manifest.json")
    manifest = read(bundle / "manifest.json")
    files = manifest.pop("files")
    assert manifest == read(folder / "start.json")
    assert manifest["attempt"] == read(bundle / "receipt.json")["attempt"]
    assert set(files) == set(read(evidence_dir / "clean.request")["files"]) - {"verdict.json"}
    for name, pair in files.items():
        path = bundle / name
        assert pair == [path.stat().st_size, sha(path)]
        if name != "receipt.json":
            assert path.read_bytes() == (folder / "raw" / name).read_bytes()


def check(name):
    folder = results / name
    raw = folder / "raw"
    selection = read(folder / "selection")
    assert selection["plan"] == sha(raw / "plan")
    if name in ("first", "selected"):
        published(folder, selection)
    else:
        assert selection == read(folder / "start.json")
        assert not (folder / "bundle").exists()
    if name == "stale":
        assert "CSVParser.java: FAILED" in (results / "stale.log").read_text()
        return selection["attempt"]
    left, right = trace(raw, "base"), trace(raw, "step")
    different = {key for key in left if left[key] != right[key]}
    bad = name in ("fault", "positive")
    answers = (raw / "difference.out").read_text().splitlines()
    assert answers == (["unsat"] * 3 + ["sat"] * 2 if bad else ["unsat"] * 5)
    assert different == (expected if bad else set())
    if name == "positive":
        assert read(raw / "verdict.json")["result"] == "accepted"
        assert "refused JVM difference" in (results / "positive.log").read_text()
    return selection["attempt"]


expected = set()
for row in read(evidence_dir / "verified.json"):
    words = list(product(events, repeat=row["length"]))
    expected.update(",".join(words[i]) for i in row["differences"])
assert len(expected) == 8
assert len({check(n) for n in ("first", "selected", "fault", "stale", "positive")}) == 5
for side, value in [("base", "throws:NoSuchElementException"), ("changed", "oak")]:
    witness = (results / (side + ".witness")).read_text().splitlines()
    assert witness[-1] == f"hasNext,close,next\tnext\t{value}\t1"
print("Five attempts. Two clean publications. All eight SG8 differences and JVM witnesses reproduced.")
