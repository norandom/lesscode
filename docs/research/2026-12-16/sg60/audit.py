"""Recompute SG60 selection and score from saved outputs, without executing the crate."""
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

import select_cases as cases

if not __debug__:
    raise RuntimeError("Enable assertions")
out = Path("out")


def read(name):
    return (out / name).read_text()


def checks(label, count):
    log = read(label + ".log")
    assert f"{count} tests run:" in log and "0 skipped" in log
    rows = re.findall(r"^\s*(PASS|FAIL) +\[.*?\] \( *\d+/\d+\) httpdate(?:::regression)? (\S+)$",
                      log, re.M)
    states = {name: result for result, name in rows}
    assert len(states) == count
    assert all(states[name] == result for result, name in rows)
    return states


def vector(label):
    assert "0 passed; 0 failed" in read(label + "-doc.log")
    values = tuple(read(label + "-values.log").splitlines())
    assert len(values) == len(panel) and all(v.isdigit() or v in ("err", "panic") for v in values)
    return values


with TemporaryDirectory() as work:
    cases.OUT = Path(work)
    (cases.OUT / "edits").mkdir()
    (cases.OUT / "mutations.json").write_text(read("mutations.json"))
    pools, selected = cases.select()
    assert pools == json.loads(read("pools.json"))
    assert list(selected.items()) == list(json.loads(read("selected.json")).items())
    for name in selected:
        assert (cases.OUT / "edits" / name).read_bytes() == (out / "edits" / name).read_bytes()

panel = cases.inputs()
assert list(panel.items()) == list(json.loads(read("inputs.json")).items())
expected = tuple(panel.values())
clean = checks("clean", 7)
for label in ("clean", "repeat", "equivalent"):
    assert vector(label) == expected
    assert checks(label, 7) == clean and set(clean.values()) == {"PASS"}
assert vector("wrong")[0] != expected[0] and "FAIL" in checks("wrong", 7).values()

before = {n: checks(n, 7) for n in selected}
values = {n: vector(n) for n in selected}
diffs = {n: [i for i, v in enumerate(vs) if v != expected[i]] for n, vs in values.items()}
survivors = {n for n in selected if before[n] == clean and diffs[n]}
witnesses = {diffs[n][0] for n in survivors}
all_pass = {**clean, **{f"case_{i}": "PASS" for i in witnesses}}
for side in ("clean", "closing"):
    assert checks("pin-" + side, len(all_pass)) == all_pass
print("case\tline\toperator\toriginal\tchanged\tfirst_index\tfirst_input\texpected\tactual\tnew_failures")
for name, meta in selected.items():
    assert set(before[name]) == set(clean)
    after = checks("pin-" + name, len(all_pass))
    failures = witnesses.intersection(diffs[name])
    assert after == {**all_pass, **before[name], **{f"case_{i}": "FAIL" for i in failures}}
    if name in survivors:
        assert diffs[name][0] in failures
    changed = diffs[name]
    if changed:
        i = changed[0]
        observation = (i, list(panel)[i], expected[i], values[name][i])
    else:
        observation = ("-",) * 4
    print(name, meta["line"], meta["operator"], "pass" if before[name] == clean else "fail",
          len(changed), *observation, len(failures), sep="\t")

# Recorded outcomes, not selection criteria. Deduplicate complete vectors before counting.
native, literal = ({values[n] for n in survivors if arm in n} for arm in ("native", "literal"))
assert (len(native), len(literal), len(native & literal)) == (7, 11, 0)
assert all(any(n.startswith(fmt + "-literal") and values[n] not in native for n in survivors)
           for fmt in cases.RANGES)

# Separate, post-hoc check. Never add these failures to the frozen score.
if Path("supplement").exists():
    extra = {}
    for name in ("clean", *selected, "closing"):
        log = Path("supplement", name + ".log").read_text()
        assert "40 tests run:" in log and "0 skipped" in log
        old = checks("pin-" + name, 25)
        repeated = {test: status for status, test in re.findall(
            r"^\s*(PASS|FAIL) +\[.*?\] \( *\d+/40\) httpdate(?:::regression)? (\S+)$", log, re.M)}
        assert repeated == old
        digits = {test: status for status, test in re.findall(
            r"^\s*(PASS|FAIL) +\[.*?\] \( *\d+/40\) httpdate::digits (\S+)$", log, re.M)}
        assert len(digits) == 15
        bad = {test for test in digits if digits[test] == "FAIL"}
        if bad:
            extra[name] = bad
    assert extra == {
        "imf-native-1": {"digit_0_5", "digit_0_6"},
        "imf-native-4": {f"digit_0_{n}" for n in range(12, 16)},
        "asc-native-3": {"digit_26_9"},
        "imf-native-5": {"digit_26_9", *(f"digit_26_{n}" for n in range(20, 24))},
    }
