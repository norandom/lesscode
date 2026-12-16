"""Recompute the evidence table and allocation sensitivity from saved execution logs."""
from collections import Counter
from itertools import combinations, product
import json
import re
import sys

from inputs import panel
from rank import OUT, allocation, digest, pools
from trial import CLEAN, BASELINE, CASES, regression


def log(name):
    return (OUT / (name + ".log")).read_text()


def tests(name):
    raw = log(name)
    if "could not compile" in raw:
        assert "error" in raw and "tests run:" not in raw
        return None
    pattern = r"^ +(PASS|FAIL) +\[.+?\] \( *(\d+)/(\d+)\) (.+)$"
    rows = re.findall(pattern, raw, re.M)
    unique = {test: status for status, _, _, test in rows}
    n = len(unique)
    assert n and {int(i) for _, i, _, _ in rows} == set(range(1, n+1)), name
    assert all(int(total) == n and unique[test] == status for status, _, total, test in rows)
    failed = list(unique.values()).count("FAIL")
    detail = f", {failed} failed" if failed else ""
    assert f"{n} tests run: {n-failed} passed{detail}, 0 skipped" in raw
    return unique


def docs(name):
    raw = log(name + "-doc")
    rows = re.findall(r"^test (src/.+?) \.\.\. (ok|ignored|FAILED)$", raw, re.M)
    results = dict(rows)
    assert len(rows) == len(results) == 21, name
    counts = Counter(results.values())
    assert counts["ignored"] == 2
    assert f'{counts["ok"]} passed; {counts["FAILED"]} failed; 2 ignored; 0 measured; 0 filtered out;' in raw
    return results


def values(name):
    if name != "setup":
        assert "Finished `dev` profile" in log(name+"-build")
        assert log(name+"-rustc") == ""
    rows = log(name+"-values").splitlines()
    assert len(rows) == len(CASES)
    for result in rows:
        if result != "panic":
            status, length, data = result.split("|")
            assert status.startswith(("Ok(", "Err("))
            bytes.fromhex(data)
            assert int(length) >= 0
    return rows


def sensitivity(arms):
    choices = (combinations(arms[a], 3) for a in ("native", "literal"))
    return dict(sorted(Counter(len(set(x+y) - {None}) for x, y in product(*choices)).items()))


def audit():
    assert CASES == [list(map(str, r)) for r in panel()]
    assert len(CASES) == len({tuple(row[:3]) for row in CASES}) == 2432
    scored = [i for i, row in enumerate(CASES) if row[3] != "diagnostic"]
    diagnostic = sorted(set(range(len(CASES))) - set(scored))
    assert len(scored) == 2221 and values("setup") == BASELINE
    assert all(BASELINE[i] == CASES[i][4] for i in scored)
    original, doc = tests("setup"), docs("setup")
    assert len(original) == 106 and set(original.values()) == {"PASS"}
    assert "FAILED" not in doc.values()
    for name in ("repeat", "equivalent"):
        assert tests(name) == original and docs(name) == doc and values(name) == BASELINE
    assert tests("wrong")["qrcode bits::alphanumeric_tests::test_iso_18004_2006_example"] == "FAIL"
    example = next(i for i, row in enumerate(CASES) if row[:3] == ["1", "0", b"AC-42".hex()])
    assert values("wrong")[example].split("|")[2] != BASELINE[example].split("|")[2]
    choices = json.loads((OUT / "selection.json").read_text())
    banks = pools()
    assert {k: len(v) for k, v in banks.items()} == {"native": 22, "literal": 12}
    slots = list(allocation(banks))
    assert list(choices) == [s[0] for s in slots] and len(slots) == 36
    clean = digest(CLEAN)
    control = [("repeat", clean)] + [(n, digest(CLEAN.replace(b"b'-' => 41,", edit)))
                                     for n, edit in (("equivalent", b"b'-' => 41_u16,"), ("wrong", b"b'-' => 40,"))]
    runs = [(name, digest(data)) for name, _, data in slots]
    order = control + runs + [("before", clean)] + [(n+"-protected", h) for n, h in runs] + [("after", clean)]
    assert log("trial").splitlines() == [n + " " + h for n, h in order]
    seen, changes, pins = {}, {}, set()
    for name, info, data in slots:
        assert info == choices[name] and data == (OUT / "edits" / name).read_bytes()
        suite = tests(name)
        if suite is None:
            result = ("invalid", None, None, [])
        else:
            assert suite.keys() == original.keys()
            d, rows = docs(name), values(name)
            assert d.keys() == doc.keys() and all((v == "ignored") == (doc[t] == "ignored") for t, v in d.items())
            state = "passed" if (suite, d) == (original, doc) else "failed"
            result = (state, suite, d, rows)
        assert seen.setdefault(info["sha256"], result) == result, name
        state, _, _, rows = result
        diff = [i for i in scored if rows[i] != BASELINE[i]] if rows else []
        if state == "passed" and diff:
            pins.add(diff[0])
        changes[name] = diff
    assert len(seen) == 24 and all(result[0] != "invalid" for result in seen.values())
    assert (OUT / "regression.rs").read_text() == regression(pins)
    new = {i: f"qrcode::regression case_{i}" for i in pins}
    augmented = original | {t: "PASS" for t in new.values()}
    assert tests("before") == tests("after") == augmented
    groups = {r: {a: [] for a in ("native", "literal", "mixed")} for r in ("1", "2")}
    print("slot", "rule", "rank", "line", "operator", "original", "scored_changes", "diagnostic_changes",
          "first_index", "new_failures", "confirmed_vector_sha256", sep="\t")
    for name, info, _ in slots:
        state, suite, _, rows = seen[info["sha256"]]
        diff = changes[name]
        extra = pins.intersection(diff)
        protected = tests(name+"-protected")
        if state == "invalid":
            assert protected is None
        else:
            assert protected == suite | {t: "FAIL" if i in extra else "PASS" for i, t in new.items()}, name
        finding = None
        if state == "passed" and diff:
            assert diff[0] in extra
            finding = digest("\n".join(rows[i] for i in scored).encode())
        block, arm, _ = name.split("-")
        groups[block][arm].append(finding)
        diag = sum(rows[i] != BASELINE[i] for i in diagnostic) if rows else "-"
        print(name, info["rule"], info["rank"], info["line"], info["operator"], state,
              len(diff) if rows else "-", diag, diff[0] if diff else "-", len(extra) if rows else "-",
              finding or "-", sep="\t")
    for block, arms in groups.items():
        dist = sensitivity(arms)
        assert sum(dist.values()) == 400
        print(block, {k: len(set(v)-{None}) for k, v in arms.items()}, dist, file=sys.stderr)
    totals = {a: set(groups["1"][a]+groups["2"][a]) - {None} for a in groups["1"]}
    print("total", {a: len(v) for a, v in totals.items()}, "shared by single rules",
          len(totals["native"] & totals["literal"]), "pins", sorted(pins), file=sys.stderr)


if __name__ == "__main__":
    audit()
