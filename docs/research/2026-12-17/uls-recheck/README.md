# Local recheck replay

Use the [protocol](protocol.md) and [R316 environment](../uls-selection/README.md).
From the checkout root use a new disposable directory under the storage
limits. The script checks the retained R316 binary even for the audit.
It uses the original commits. Publication changes those heads in a live run.

```bash
set -euo pipefail
r=$PWD/docs/research/2026-12-17
export P=$r/uls-receivers D=$r/uls-receipt A=$r/uls-criterion
export C=$r/uls-cursor B=$r/uls-binding T=$r/uls-selection K=$r/uls-recheck
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-recheck-audit.XXXXXX")
(cd "$K" && sha256sum --quiet -c SHA256SUMS)
bash "$K/replay.sh" | diff -u "$K/audit.txt" -
```

For a live comparison use a separate empty W and run the first eight
lines of [replay.sh](replay.sh) through the live hash check. Then run
`trial timeout 480 python3 -Bu /kit/live.py` with stdout and stderr
in W/live.txt. Archive records and live.txt from W. Audit in a separate
new directory as above with the new archive. Expect different times
and identifiers. Inspect all exit decisions and preserve discrepancies.
Check inactivity and ownership before cleaning scratch.
