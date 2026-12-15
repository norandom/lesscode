"""Host-only comparison after generation. No files are written by this scorer."""
import json
from pathlib import Path
import sys

assert __debug__
trial = Path(sys.argv[1])
oracle = trial / "oracle"
results = trial / "sg46/results"


def comparable(path):
    data = json.loads(path.read_bytes())
    data["scope"].sort()
    item, = data["criteria"]
    return data, item.pop("command")


old, prior = comparable(oracle / "step.json")
new, actual = comparable(results / "generated.json")
assert new == old and actual != prior and actual[:2] == ["/trial/bind", "execute"]
print("Matched declaration except scope order and command. New command", actual)
if (results / "plan.json").exists():
    def rows(path):
        plan = json.loads(path.read_bytes())
        assert not plan["incomplete"] and plan["receipt"] == "step-plan-v1"
        return sorted(plan["functions"], key=lambda row: (row["file"], row["function"]))

    observed = rows(results / "plan.json")
    assert len(observed) == 7 and observed == rows(oracle / "plan.json")
    target, = [row for row in observed if row["function"] == "with_repairs"]
    assert (target["noticed"], target["unnoticed"]) == (10, 1)
    print("All seven native rows matched, including 10 noticed and one missed.")
