"""Compare the executed calls and attempts with independent SG49 observations."""
from pathlib import Path
import hashlib
import json
import sys

assert __debug__
trial = Path(sys.argv[1])
archive = trial / "old/results"
fresh = trial / "sg46/results"
live = trial / "sg46/live"


def read(path):
    return json.loads(path.read_bytes())


def check_attempt(index, case):
    folder = live / str(index)
    old = archive / case
    now = fresh / case
    start, end = [read(folder / name) for name in ("start.json", "end.json")]
    link = read(now / "attempt.json")
    assert start["id"] == end["id"] == link["id"] == index
    assert start["attempt"] == hashlib.sha256((now / "attempt.json").read_bytes()).hexdigest()
    assert start["captures"] == (read(live / str(index - 1) / "end.json")["captures"] if index > 1 else {})
    for key in ["plan", "base", "revision"]:
        assert link[key] == start[key] == end[key]
    for key in ["original", "base", "source", "tests"]:
        assert link[key] == read(old / "attempt.json")[key]
    assert end["exit"] == int(case != "repair")
    assert read(old / "verdict.json")["hashes"]["scope"] == read(now / "verdict.json")["hashes"]["scope"]
    for name in end["files"]:
        path = fresh / ("scheduled.json" if index == 1 else "regression.json") if name == "selected.json" else now / name
        assert path.read_bytes() == (folder / name).read_bytes()
    print(case, link["revision"], link["source"], link["tests"])


def check_calls(index, case, count):
    folder = live / str(index)
    now = fresh / case
    for ext in ["smt2", "out", "status", "err"]:
        assert sorted(folder.glob("[0-9]*." + ext)) == [folder / f"{n}.{ext}" for n in range(1, count + 1)]
    if not count:
        assert not (trial / "sg46/proofs" / str(index)).exists()
        return
    for number in range(1, count + 1):
        assert (folder / f"{number}.status").read_text() == "exit status: 0"
        assert not (folder / f"{number}.err").read_bytes()
    for name, ext in [("query.smt2", "smt2"), ("solver.out", "out")]:
        expected = (archive / case / name).read_bytes()
        assert expected == (folder / f"{count}.{ext}").read_bytes() == (now / name).read_bytes()
    if count == 2:
        assert (folder / "1.out").read_bytes() == b"sat\n"
        assert (folder / "2.smt2").read_bytes() == (folder / "1.smt2").read_bytes() + b"(get-value (history))\n"
        replay = read(now / "receipt.json")["solver_witness"]
        assert replay == read(archive / case / "receipt.json")["solver_witness"]
        assert replay["index"] == 198 and replay["word"] == [2, 6, 2]
        for side in ("base", "step"):
            assert replay[side] == read(now / "observed.json")[side][198]
        assert replay["base"] != replay["step"]


assert read(archive / "scheduled.json") == read(fresh / "scheduled.json")
protected = read(fresh / "regression.json")
assert protected == dict(read(archive / "regression.json"), base=protected["base"])
for i, (name, calls) in enumerate([("missed", 2), ("pinned", 0), ("repair", 1)], 1):
    check_attempt(i, name)
    check_calls(i, name, calls)
assert (live / "active.json").read_bytes() == (live / "3/end.json").read_bytes()
print("Captured SAT, witness 198 and replay, no pinned call, UNSAT. SG49 final pairs match.")
