"""Compare R397's results with R341 by exact case and decision."""

from pathlib import Path
from collections import Counter
import json, os

w = Path(os.environ["W"])
records = json.loads((w / "matrix.json").read_text())
assert len(records) == 936
def key(row): return (row[0], row[1], row[3], row[4])
old = {key(r): r for r in records if r[2] == "old"}
new = {key(r): r for r in records if r[2] == "new"}
third = {key(r): r for r in records if r[2] == "third"}
assert len(old) == len(new) == len(third) == 312
decision_differences = []
text_differences = []
for k in sorted(new):
    if new[k][5] != third[k][5]: decision_differences.append([*k, new[k][5], third[k][5]])
    if new[k][6] != third[k][6]: text_differences.append([*k, new[k][6], third[k][6]])
out = {
    "cases": 30, "paired_commands": 312,
    "third_status": dict(Counter(str(r[5]) for r in third.values())),
    "decision_differences": decision_differences,
    "output_differences": text_differences,
}
Path("docs/research/2026-12-18/uls-wide-reader-replay/decisions.json").write_text(json.dumps(out, indent=2) + "\n")
assert not decision_differences, decision_differences[0]
print(f"{len(third)} paired decisions agree; {len(text_differences)} output differences")
