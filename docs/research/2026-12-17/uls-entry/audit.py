"""Reconcile both passes with the archived five-language results and the build manifests."""
from pathlib import Path
import hashlib
import json

assert __debug__
first, repeat, prior = Path("first"), Path("repeat"), Path("earlier/runs")
plan, files = (json.loads(Path(f + ".json").read_text()) for f in ["plan", "files"])
keys = list(plan)


def record(root, name):
    return [json.loads(row) for row in (root / name).read_text().splitlines()]


def raw(root, key):
    return [(root / (key + suffix)).read_bytes() for suffix in [".out", ".err"]]


def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


statuses = {}
for root, names in [(first, keys), (repeat, keys[20:])]:
    log = record(root, "log")
    assert [r[0] for r in log] == names
    for key, code, start, end, args in log:
        assert plan[key] == args
        if root == repeat:
            assert code == statuses[key] and raw(first, key) == raw(repeat, key), key
        statuses[key] = code
original = {key: rc for key, rc, *_ in record(prior, "calls")}
for key in keys[:20]:
    old = "first-" + key
    assert raw(first, key) == raw(prior, old) and statuses[key] == original[old], key
print("R318 status and streams identical", len(keys[:20]), "selection repeats", len(keys[20:]))
pack = "2a49dd0a544eeb3665fb6a2f3cc8169cd8854176b74b2c86a2735b4586d769b1"
good = {"read.js", "nested-read.mjs", "nested-legal.js", "literal.js", "good_mut"}
blocked = {}
for k in keys[20:]:
    bad = k.startswith("ts_") or k in {"invalid-read.js", "malformed"}
    assert statuses[k] == (3 if bad else 0 if k in good else 1), k
    if bad:
        assert (b"package.json" if k == "invalid-read.js" else b"conflicting") in raw(first, k)[1]
        continue
    rec = json.loads(raw(first, k)[0] if k != "saved" else (first / "result/report.json").read_bytes())
    assert rec["pack_sha256"] == pack and rec["passed"] == (k in good), k
    if k not in good:
        assert len(rec["blocked"]) == 1
        item = rec["blocked"][0]
        area, file = item["file"].removeprefix("./").split("/", 1)
        assert item["sha256"] == files[area][file]
        blocked[k] = item["gaps"][0]
for k in ["base", "restored", "saved", "equivalent", "nested", "absent", "missing", "stale"]:
    gap = blocked[k]
    assert gap["line"] == 2 and gap["request"] == "../uuid-bin.js"
    bin_info = gap["bins"][0]
    assert bin_info["relation"] == {"missing": "missing", "stale": "different bytes"}.get(k, "same bytes")
    if k in ["missing", "stale"]:
        assert "target" not in bin_info
    elif k == "absent":
        assert bin_info["target"] == "missing"
    else:
        assert bin_info["target"]["sha256"] == "daa130ca926ffac9d538d47e82c7b9bbbd894006ab8a90dead255c21c58233cb"
        assert bin_info["mode"] == ("commonjs" if k == "nested" else "module")
for op in ["analyze", "measure-scope", "mutate"]:
    assert blocked["entry_" + op] == blocked["base"]
    assert blocked["emitted_" + op]["bins"][0]["relation"] == "declared"
    assert blocked["unknown_" + op]["bins"] == []
    assert "CommonJS" in blocked["conflict_" + op]["reason"]
    assert blocked["side_" + op]["request"] == "./read.js"
assert blocked["choose.js"]["request"] is None and "CommonJS" in blocked["mixed"]["reason"]
assert json.loads(raw(first, "base")[0]) == json.loads((first / "result/report.json").read_bytes())
for root in (first, repeat):
    assert set(p.name for p in (root / "result").iterdir()) == {"good_mut", "report.json"}
    mutants = json.loads(raw(root, "good_mut")[0])["mutants"]
    assert len(mutants) == 3 and all(sha(root / "result/good_mut" / m["file"]) == m["sha256"] for m in mutants)
print(len(blocked), "partial,", len(good), "structural,", len(keys[20:])-len(blocked)-len(good), "input refusals")
challenge = Path("challenge")
assert {k: rc for k, rc, *_ in record(challenge, "log")} == {"parse":3, "binding":0, "under":1, "outer":1, "inner":0}
assert b"does not parse" in raw(challenge, "parse")[1]
for k in ["outer", "under"]:
    assert b"CommonJS" in raw(challenge, k)[0]
assert json.loads(raw(challenge, "inner")[0])["total"]["functions"] == 1
binding = json.loads(raw(challenge, "binding")[0])
assert binding["passed"] and not binding["sites"] and not binding["gaps"]
print("missed conflict below package root, missed binding-only import, malformed JS refused")
