"""Unblind completed outputs and compare with the preregistered observations."""
from collections import Counter, defaultdict
from pathlib import Path
import json


def rows(name):
    return [json.loads(line) for line in Path(name).read_bytes().splitlines()]


def expected(attempt, side):
    if side == "step-run":
        if attempt in {"E/silent", "E/stale", "G/late"}:
            return "contradict"
        if attempt in {"G/old", "G/missing", "G/early"}:
            return "gap"
    return "agree" if attempt.startswith("G/") else "gap"


results = rows("answer")
assert results == rows("again")[::-1], "order dependence"
assert len(results) == 441
overlay = json.loads(Path("overlay.json").read_bytes())
counts = defaultdict(Counter)
statuses = defaultdict(Counter)
altered = {}
originals = {}
for (key, meta), answer in zip(rows("key"), results, strict=True):
    verdict = answer["finding"]
    gaps = answer["gaps"]
    if meta is None:
        assert key not in altered and gaps
        assert verdict == ("contradict" if key == "partial" else "gap"), (key, answer)
        if key == "partial":
            assert answer["conflicts"][0][0] == "bytes" and "coverage" in gaps
        altered[key] = answer
        continue
    attempt, side, worker, status = meta
    assert verdict == expected(attempt, side), (key, answer)
    assert key not in originals
    originals[key] = verdict
    if verdict == "contradict":
        if attempt.startswith("E/"):
            assert "build" in gaps and answer["conflicts"][0][0] == "extra"
        else:
            assert not gaps and answer["conflicts"][0][0] == "bytes"
    if verdict == "agree":
        assert not gaps
    counts[attempt, side][verdict] += 1
    if side == "step-run":
        statuses[attempt][status] += 1
    if attempt in {"G/added", "G/recover"} and side == "step-run":
        stream = (Path(key) / "out").read_text()
        assert status == 1 and "actual: [ 0, 0 ]" in stream and "expected: [ 64, 128 ]" in stream
        assert overlay[attempt][:2] == ["refused", True]
assert overlay["G/recover"] == ["refused", True, 0, 20]
assert len(altered) == 20 and len(originals) == 421
sample = Path("sample.key").read_text().splitlines()
judgments = [line.split()[1] for line in Path("/study/manual.txt").read_text().splitlines()]
assert len(sample) == 8 and judgments == [originals[k] for k in sample]
print("direct", len(sample), "matched")
print("real calls", len(originals), sorted(Counter(originals.values()).items()))
print("altered", len(altered), sorted(Counter(a["finding"] for a in altered.values()).items()))
print("order", "identical")
with open("attempts.tsv", "w") as f:
    print("attempt", "native", "void", "fresh", "reused", "base_agree", "base_contradict",
          "base_gap", "step_agree", "step_contradict", "step_gap", "step_exit0", "step_exit1",
          "step_exit2", sep="\t", file=f)
    for name in sorted(overlay):
        total = [counts[name, side][finding] for side in ["base-run", "step-run"]
                 for finding in ["agree", "contradict", "gap"]]
        assert sum(total[:3]) and sum(total[3:]) == sum(statuses[name].values())
        print(name, *overlay[name], *total, *[statuses[name][i] for i in range(3)], sep="\t", file=f)
with open("changes.txt", "w") as f:
    for key, answer in sorted(altered.items()):
        print(key, answer["finding"], *answer["gaps"], file=f)
