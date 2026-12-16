"""Check the archived SG59 comparison and derive the witness table."""
import json
from pathlib import Path

from cases import changes, digest, observer, population, regression

if not __debug__:
    raise RuntimeError("Enable assertions")


def text(name):
    return Path("out", name).read_text()


def observations(name):
    assert "2 tests run: 2 passed, 0 skipped" in text(name + ".log")
    assert "4 passed; 0 failed" in text(name + "-doc.log")
    values = list(map(int, text(name + "-values.log").splitlines()))
    assert len(values) == 438
    return values


plan = json.loads(text("plan.json"))
run = json.loads(text("run.json"))
assert not plan["incomplete"] and not run["incomplete"] and run["void"] is None
assert run["annotation_decisions"] is None and run["invalid_before_run"] == 0
assert run["workers"][0]["closing_baseline_passed"]
for file, expected_hash in run["source_files_sha256"].items():
    assert digest(Path("keys", file).read_bytes()) == expected_hash
mutant, = run["mutants"]
helper = Path("keys/src/lib.rs").read_bytes()
assert digest(helper.replace(b'expect("empty string")', b'expect("")')) == mutant["sha256"]
assert mutant["class"] == "survived" and mutant["reused_from"] is None
keys = population()
assert observer(keys) == text("observe.rs")
baseline = observations("baseline")
for case in ("repeat", "equivalent", "native"):
    assert observations(case) == baseline
assert "literal out of range for `u32`" in text("invalid.log")

manifest = json.loads(text("variants.json"))
variants = dict(changes(Path("keys/src/key.rs").read_bytes()))
assert manifest == {name: digest(data) for name, data in variants.items()}
assert len(set(manifest.values())) == 33 and mutant["sha256"] not in manifest.values()
witnesses = []
affected = set()
print("line\tchanged_inputs\tfirst_input\tbefore\tafter")
for name in variants:
    if not name.isdigit():
        continue
    values = observations(name)
    changed = [i for i in range(len(keys)) if baseline[i] != values[i]]
    assert changed and not affected.intersection(changed)
    assert all(values[i] == baseline[i] + 1 for i in changed)
    affected.update(changed)
    i = changed[0]
    witnesses.append((keys[i], baseline[i]))
    log = text(f"pin-{name}.log")
    assert "3 tests run: 2 passed, 1 failed, 0 skipped" in log
    assert f"panicked at tests/legacy.rs:{len(witnesses) + 5}:" in log
    assert f"left: {values[i]}\n" in log and f"right: {baseline[i]}\n" in log
    print(name, len(changed), keys[i], baseline[i], values[i], sep="\t")
assert len(witnesses) == 31 and len(affected) == 376
assert regression(witnesses) == text("legacy.rs")
for label in ("clean", "closing"):
    assert "3 tests run: 3 passed, 0 skipped" in text(f"pin-{label}.log")
    assert "4 passed; 0 failed" in text(f"pin-{label}-doc.log")
