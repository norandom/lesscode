"""Compare the executed SG55 and frozen R287 archives, including both arms."""
import hashlib
import json
from pathlib import Path
import sys

assert __debug__
fresh, earlier = map(Path, sys.argv[1:])


def read(path):
    return json.loads(path.read_bytes())


def check_arm(number, case, changes):
    now = fresh / "live" / str(number)
    old = earlier / "live" / str(number)
    for name in ("inputs", "predicted", "observed", "values", "relation"):
        assert read(now / (name + ".json")) == read(old / (name + ".json")), name
    for name in ("1.smt2", "1.out", "2.smt2", "2.out"):
        if (old / name).exists():
            assert (now / name).read_bytes() == (old / name).read_bytes()
    receipt = read(now / "receipt.json")
    reference = read(old / "receipt.json")
    for key in reference.keys() - {"revision"}:
        assert receipt[key] == reference[key], key
    assert receipt["revision"] == read(now / "attempt.json")["revision"]
    assert receipt["differences"] == changes
    print(case, receipt["revision"], receipt["solver"], changes, "differences. All ordered records matched.")


def count_controls():
    for number, case, builds, inputs, pending in [(1, "missed", 10, 11, 10), (2, "pinned", 0, 0, 2),
                                                 (3, "repair", 9, 10, 5)]:
        check = fresh / "results" / case / "check.log"
        assert check.read_text().count(' 1 Error: "') == pending
        if builds:
            assert (fresh / f"out/build-{number}.log").read_text().count("withheld") == builds
            assert (fresh / f"out/relation-{number}.log").read_text().count("no capture, record and guard refused") == inputs
    assert not (fresh / "live/2/build.json").exists()
    assert not (fresh / "live/4/end.json").exists()
    log = (fresh / "out/decisions.log").read_text().splitlines()
    for operation, count in (("record", 56), ("guard", 29)):
        assert sum(" " + operation + " " in line and " 1 refused " in line for line in log) == count


check_arm(1, "missed", 77)
check_arm(3, "repair", 0)
count_controls()
extra = fresh / "out/extra"
predictions = read(extra / "predicted.json")
assert predictions == list(map(json.loads, (extra / "observed.jsonl").read_bytes().splitlines()))
assert len(predictions) == 399
for case in ("missed", "repair"):
    prior = read(earlier / "results" / case / "observed.json")["step"]
    differences = sum(x != y for x, y in zip(prior, predictions, strict=True))
    assert differences > 0
    print("extra comparison versus", case, differences)
pins = read(fresh / "out/contract.json")["pins"]
assert pins == read(fresh / "live/3/end.json")
for path, digest in pins["captures"].items():
    assert hashlib.sha256((fresh / Path(path).relative_to("/trial")).read_bytes()).hexdigest() == digest
print(len(pins["captures"]), "captures verified")
