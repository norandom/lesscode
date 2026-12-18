import json
from pathlib import Path

assert __debug__
a, b = Path("first-trial/results"), Path("results")


def rows(d):
    return [json.loads(r) for r in (d / "log").read_text().splitlines()]


x, y = rows(a), rows(b)
assert len(x) == len(y) == 60
assert [r[:2] + r[4:] for r in x] == [r[:2] + r[4:] for r in y]
for name, *_ in x:
    for suffix in [".out", ".err"]:
        assert (a / (name + suffix)).read_bytes() == (b / (name + suffix)).read_bytes()
print("60 statuses, commands and review environments identical. 120 streams byte-identical")
summary = json.loads(Path("budget1.json").read_text())["summary"]
assert summary["total"] == 151 and not any(summary[k] for k in ("exceeded", "missing", "unlisted"))
print(summary)
