"""Add absolute counts for identical production paths. Decisions use the joint scope."""
import json
from pathlib import Path
import subprocess as sp
import sys

assert __debug__
trial_dir = Path(sys.argv[1])
before = trial_dir / "base/full/model/src"
after = trial_dir / "full/model/src"
metrics = trial_dir / "metrics"


def count(src):
    result = sp.run(["lesscode-core", "deconvolute", "density", "--lang", "rust",
                     "--baseline", src, "--candidate", after / src.name], capture_output=True)
    data = json.loads(result.stdout)
    assert result.returncode == int(not data["passed"])
    return {key: data[key] for key in ("baseline_size", "candidate_size")}


assert sorted(p.name for p in before.glob("*.rs")) == sorted(p.name for p in after.glob("*.rs"))
counts = {p.name: count(p) for p in sorted(before.glob("*.rs"))}
assert [name for name, row in counts.items() if row["baseline_size"] != row["candidate_size"]] == ["measure.rs"]
for side in ("baseline_size", "candidate_size"):
    print(side, {k: sum(row[side][k] for row in counts.values()) for k in ("tokens","nodes","lines")})
(metrics / "production-counts.json").write_text(json.dumps(counts, indent=2))
