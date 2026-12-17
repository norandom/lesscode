# Replay the comparison with labels withheld

From the checkout root in Bash use [the frozen limits](protocol.md)
and the [same offline image](../uls-receivers/run.sh). The preparer
verifies the selected record, projects it and shuffles the cases. Only
the auditor reads the answer key. Git paths and outcomes are absent
from the reader input. The reader runs with only its source mounted.

```bash
set -euo pipefail
export K=$PWD/docs/research/2026-12-17/uls-compare
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-compare-replay.XXXXXX")
for d in "$K" "$K/../uls-witness"; do (cd "$d"; sha256sum --quiet -c SHA256SUMS); done
tar xf "$K/../uls-witness/records.tar.xz" -C "$W" records
bash "$K/run.sh" | diff -u "$K/audit.txt" -
(cd "$W"; sha256sum -c "$K/results.sha256")
```

The [results](audit.txt) name live comparisons and their first
different event at a zero-based index. The final counts also include
the synthetic controls. Remove only verified inactive scratch.
