# Verify the hosted candidate

The [dispatch](https://github.com/norandom/lesscode/actions/runs/50370288636)
uses a single commit on 177b3003. The R407 comparison source is
85261a25 with [the pinned patch](../uls-scope-limits/revised.diff.xz)
applied with two path components stripped. The exact native tree is
312db5a711a686820a03801be4fda28b7fce3623. The other differences from
hosted main are .kiro/vocabulary.toml and the examples under
docs/examples/report-set. These are inputs in the Dagger filter.
The workflow, tool installation, checks and job timeouts are unchanged.

To verify the archive hashes and recorded results during GitHub's
retention period, use Python 3.11 or later and GitHub CLI with read
access. From the repository root set W to a fresh absolute directory
under the lesscode cache. The audit reads ZIP members in memory.

```bash
set -eu
K=$PWD/docs/research/2026-12-18/uls-hosted-selection
cd "$W"
url=repos/norandom/lesscode/actions
gh api "$url/runs/50370288636/artifacts" > artifacts.json
python3 - <<'PY'
import json
from pathlib import Path
import subprocess
artifacts = json.loads(Path("artifacts.json").read_text())["artifacts"]
assert sum(a["size_in_bytes"] for a in artifacts) <= 2**31
for item in artifacts:
    name = item["name"]
    assert Path(name).name == name and name.startswith("native-core-")
    with open(name + ".zip", "xb") as output:
        subprocess.run(["gh", "api", f"repos/norandom/lesscode/actions/artifacts/{int(item['id'])}/zip"],
                       check=True, stdout=output)
PY
python3 -B "$K/audit.py" "$W"
```

Verify the run SHA and all six jobs separately. A successful individual
archive cannot establish workflow success. A missing or expired archive
leaves its independent replay unavailable. Never import fixture-private
state into a user checkout.

The [recorded audit](audit.json) is expected to exit 1 after reporting
all five artifacts. Compare the output with the file and inspect the
[seven Cargo errors](locked-errors.txt) and [job conclusions](run.json).
The Step guard job has no native test archive.

## Reproduce the lockfile diagnosis

Use the isolated commit only. In a fresh disposable directory under
the Lesscode cache, extract `git archive b7a897bc native model tools/guide-optimizer`.
From that extracted root apply [the candidate correction](consumer-locks.diff.xz)
with `xz -dc "$K/consumer-locks.diff.xz" | git apply -`. Mount the
result read-only at /workspace in rust:1.98.1-bookworm. Supply a
disposable Cargo home with the pinned registry packages. Resolve the
native manifest first with the same locked command and network access
if the pinned grammar is missing. In the container, from /workspace
with networking disabled, use the following for the two consumers.

```bash
set -eu
for dir in model tools/guide-optimizer; do
  cargo metadata --format-version 1 --all-features \
    --filter-platform x86_64-unknown-linux-gnu --locked --offline \
    --manifest-path "$dir/Cargo.toml" > /dev/null
done
```

This checks resolution only. Keep the patch separate from the hosted
result. The candidate tested by Actions did not include these changes.
