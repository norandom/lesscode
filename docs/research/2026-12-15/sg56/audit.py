"""Check an extracted receipt directory without executing the prototype or the specimen."""
import hashlib
import itertools
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile

assert __debug__
trial_dir = Path(sys.argv[1]).resolve()
files = trial_dir / "a"
proofs = trial_dir / "out"
reviewed = (files / "unprotected-plan.json").exists()


def read(path):
    return json.loads(path.read_bytes())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def domain():
    spans = list(range(7)) + [20]
    inputs = [[t, n, f, p, q] for t in spans for n in range(t + 1)
              for p in range(t - n + 1) for f in range(p + 1) for q in (0, 1)]
    for t in [2**32 - 1, 2**32 - 4]:
        for p in [0, t // 2, t // 4 * 3, t - 1, t]:
            inputs.extend([[t, 0, p, p, 0], [t, 0, 0, p, 1]])
    return inputs + [[n, mask] for n in range(7) for mask in range(2**n)]


def git(*args):
    return sp.check_output(["git", "-C", store, *args])


def lines(path):
    return list(map(json.loads, path.read_bytes().splitlines()))


def inventory(folder):
    return {f.name: digest(f.read_bytes()) for f in folder.iterdir()}


def build(folder, side):
    data = read(folder / f"{side}.build.json")
    assert len(data["files"]) == 10
    for name, sha in data["files"].items():
        assert digest(git("show", data["revision"] + ":" + name)) == sha
    return data["revision"]


def check_query(folder, inputs, differences):
    rows = (folder / "query.smt2").read_text().splitlines()
    assert rows[:3] == ["(set-logic QF_LIA)", "(declare-const history Int)", "(assert (or"]
    assert rows[-2:] == ["))", "(check-sat)"]
    groups = {}
    actual = [lines(folder / (arm + ".jsonl")) for arm in ("base", "step")]
    for i, (x, y, row) in enumerate(zip(*actual, rows[3:-2], strict=True)):
        a, b = [groups.setdefault(json.dumps(v, sort_keys=True), len(groups)) for v in (x, y)]
        assert row == f" (and (= history {i}) (distinct {a} {b}))"
    receipt = read(folder / "receipt.json")
    assert receipt["differences"] == len(differences)
    assert receipt["answer"] == ("sat" if differences else "unsat")
    assert (folder / "query.out").read_text() == receipt["answer"] + "\n"
    if differences:
        assert (folder / "witness.smt2").read_text() == "\n".join(rows) + "\n(get-value (history))\n"
        index, word = receipt["witness"]
        assert (folder / "witness.out").read_text() == f"sat\n((history {index}))\n"
        assert index in differences and word == inputs[index] and word[0] == 1
        replay(folder, index, actual)
    else:
        assert not (folder / "witness.smt2").exists()


def replay(folder, i, records):
    for side in (0, 1):
        assert read(folder / f"replay-{i}-{side}.json") == records[side][i]


def check_pair(label, expected, covered):
    folder = proofs / label
    inputs = read(folder / "inputs.json")
    assert inputs == domain()
    base, step = build(folder, "base"), build(folder, "step")
    assert base == git("rev-parse", "main").decode().strip()
    assert (folder / "repeat.jsonl").read_bytes() == (folder / "base.jsonl").read_bytes()
    records = [lines(folder / (arm + ".jsonl")) for arm in ("base", "step")]
    diff = [i for i, pair in enumerate(zip(*records, strict=True)) if pair[0] != pair[1]]
    assert len(records[0]) == len(inputs) == 4109 and len(diff) == expected
    assert diff == read(folder / "differences.json")
    if diff:
        replay(folder, diff[0], records)
    if label in ("missed", "literal"):
        assert not any(inputs[i][0] in (5, 20) for i in diff)
    if covered:
        for i, side in enumerate(("base", "step")):
            assert records[i] == read(folder / f"{side}.predicted.json")
            if reviewed:
                assert not (folder / f"{side}.stderr").read_bytes()
        check_query(folder, inputs, diff)
        assert read(folder / "receipt.json")["revision"] == step
    else:
        assert not (folder / "query.smt2").exists()
    print(label, step, len(diff), "differences", "solved" if covered else "withheld")


def plans():
    initial, protected = [read(files / f"{name}.json") for name in ("initial", "protected")]
    assert initial["domain"] == protected["domain"] == domain()
    assert initial["tests"] != protected["tests"]
    assert initial["smt"] == protected["smt"] == "required"
    for miss in ("absent", "true"):
        assert read(files / f"{miss}.json") == initial
    if reviewed:
        for plan, name in [(initial, "unprotected-plan"), (protected, "threshold-plan")]:
            raw = (files / f"{name}.json").read_bytes()
            assert plan["plan"] == digest(raw) and not json.loads(raw)["incomplete"]
        assert initial["plan"] != protected["plan"]


def attempts():
    plans()
    previous = None
    for label in ["missed", "literal", "pinned-fault", "pinned-literal", "repair", "repeat", "interrupted"]:
        item = proofs / label / "start.json"
        state = read(item)
        assert state["previous"] == previous and state["attempt"] == label
        plan = "initial" if label in ("missed", "literal") else "protected"
        assert state["plan"] == digest((files / (plan + ".json")).read_bytes())
        assert git("rev-parse", state["revision"] + ":tests").decode().strip() == read(files / (plan + ".json"))["tests"]
        previous = digest(item.read_bytes())
        if label in ("repair", "repeat"):
            previous = digest((proofs / (label + ".seal")).read_bytes())
        if label.startswith("pinned") or label == "interrupted":
            assert sorted(p.name for p in item.parent.iterdir()) == ["start.json"]
    assert read(proofs / "interrupted/start.json") == read(trial_dir / "active.json")


def outcomes():
    expected = {"missed": ["planted faults", "evidence for criteria"], "literal": ["evidence for criteria"],
                "pinned-fault": ["tests and fault runs"], "pinned-literal": ["tests and fault runs"],
                "repair": [], "repeat": []}
    for label, rejected in expected.items():
        v = read(files / label / "verdict.json")
        assert v["revision"] == read(proofs / label / "start.json")["revision"]
        assert [x["name"] for x in v["checks"] if x["result"] != "pass"] == rejected
        assert v["result"] == ("refused" if rejected else "accepted")
        assert v["size"] == {"nodes": [2868, 2851], "tokens": [3718, 3696]}
    for fault, pin in [("missed", "pinned-fault"), ("literal", "pinned-literal")]:
        assert (files / fault / "ids").read_text().splitlines()[1] == (files / pin / "ids").read_text().splitlines()[1]


def publication():
    for label in ("repair", "repeat"):
        seal = read(proofs / (label + ".seal"))
        commit = label + "-clean"
        assert seal["captures"] == inventory(proofs / label)
        assert seal["files"] == inventory(files / label / "published")
        assert git("rev-parse", commit + "^").decode().strip() == seal["revision"]
        for name, sha in seal["files"].items():
            assert digest(git("show", commit + ":.kiro/specs/thresholds/" + name)) == sha
        assert git("show", commit + ":.kiro/steps/ledger.jsonl") == (files / label / "ledger").read_bytes()
        assert b"accepted" in (files / f"{label}-accepted.log").read_bytes()
        assert b"already" in (files / f"{label}-unchanged.log").read_bytes()
    assert (files / "repair/ledger").read_bytes() == (files / "repeat/ledger").read_bytes()
    for case, operation in itertools.product(["missing", "altered", "swapped", "earlier", "receipt",
                                               "capture", "old", "interrupted"], ["record", "guard"]):
        raw = (files / f"{case}-{operation}.log").read_bytes()
        assert raw.startswith(b"refused ") if reviewed else b"panicked" in raw
    assert git("show", "swapped:.kiro/specs/thresholds/query.smt2") == (proofs / "literal/query.smt2").read_bytes()


def outputs():
    folder = proofs / "call"
    assert read(folder / "output-witness.json") == {"index": 0, "word": [0, 0, 0, 0, 0], "effect": "stderr"}
    assert (folder / "output-base.stderr").read_bytes() == b""
    assert (folder / "output-step.stderr").read_bytes() == b"observed\n" * 3
    assert (folder / "step.stderr").read_bytes() == b"observed\n" * (4109 * 3)
    assert b"FAIL" in (files / "pin-call.log").read_bytes() and b"FAIL" in (files / "pin-early.log").read_bytes()
    assert read(proofs / "shared/wrong-record.json") == lines(proofs / "shared/base.jsonl")[2]


with tempfile.TemporaryDirectory(dir=trial_dir.parent) as temp:
    store = Path(temp) / "trees"
    sp.run(["git", "clone", "-q", "--mirror", files / "history.bundle", store], check=True)
    git("fsck", "--full", "--no-dangling")
    for case, n in {"missed": 7, "literal": 10, "clean": 0, "rename": 0, "repair": 0, "repeat": 0}.items():
        check_pair(case, n, True)
    for case in ("write", "call", "branch", "early", "shared"):
        check_pair(case, 3279 if case == "early" else 0, False)
    attempts()
    outcomes()
    publication()
    if reviewed:
        outputs()
    print("Verified attempts, all native outcomes, captures and publication.", "Reviewed repeat" if reviewed else "First run")
