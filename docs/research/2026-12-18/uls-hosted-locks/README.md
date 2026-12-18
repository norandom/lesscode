# Replay the corrected candidate audit

Use Python 3.11 or later with GitHub CLI read access. The
[workflow](https://github.com/norandom/lesscode/actions/runs/50376662504)
has one dispatch. Use a fresh directory W under ~/.cache/lesscode,
or the retained raw evidence for this run if the artifacts have expired.
The audit reads the ZIP members directly and imports the hash-pinned
[R411 checks](../uls-hosted-selection/audit.py). Keep both directories
together. Run the following from the repository root for a fresh download.

```bash
set -eu
K=$PWD/docs/research/2026-12-18/uls-hosted-locks
W=$(mktemp -d "$HOME/.cache/lesscode/uls-lock-audit.XXXXXX")
cd "$W"
gh run view 50376662504 --json headSha,headBranch,status,event,conclusion,attempt,jobs,url,createdAt,updatedAt > run.json
gh api repos/norandom/lesscode/actions/runs/50376662504/artifacts > artifacts.json
python3 - <<'PY'
import json
from pathlib import Path
import subprocess
items = json.loads(Path("artifacts.json").read_text())["artifacts"]
assert len(items) == 5 and sum(a["size_in_bytes"] for a in items) <= 2**31
for item in items:
    name = item["name"]
    assert item["workflow_run"]["id"] == 50376662504
    assert Path(name).name == name and name.startswith("native-core-")
    with open(name + ".zip", "xb") as out:
        subprocess.run(["gh", "api", f"repos/norandom/lesscode/actions/artifacts/{int(item['id'])}/zip"],
                       check=True, stdout=out)
PY
python3 -B "$K/audit.py" "$W" > observed.json
cmp observed.json "$K/audit.json"
```

With a retained export, use the last two commands with W set to that
directory and write observed.json in a disposable directory. Compare
the six job identities, conclusions and attempt with [the record](run.json).
To verify the candidate from the repository root, use a fresh W,
the same K and a disposable Git index. This checks the
[R411 correction](../uls-hosted-selection/consumer-locks.diff.xz)
against its actual parent without changing the live checkout.

```bash
(
  set -euo pipefail
  export GIT_INDEX_FILE="${W:?}/candidate.index"
  test ! -e "$GIT_INDEX_FILE"
  git read-tree b7a897bc
  xz -dc "$K/../uls-hosted-selection/consumer-locks.diff.xz" | git apply --cached -
  test "$(git write-tree)" = "$(git rev-parse 'fee0dd31^{tree}')"
)
```
