# Replay the policy comparison

Use Bash, Docker, the [offline image](../../2026-12-17/uls-receivers/run.sh)
and the two retained Linux binaries. The [script](replay.sh)
checks the binaries against the frozen logs and verifies the archives.
Run from the repository root with new scratch. These binaries are
local research evidence. They are not distributed with the project.

```bash
set -euo pipefail
export R=$PWD/docs/research/2026-12-17 Y=$PWD/docs/research/2026-12-18
export P=$R/uls-receivers Q=$R/uls-unseen J=$Y/uls-generated
export Z=$Y/uls-resolution V=$Y/uls-collection I=$Y/uls-invocation
export X=$Y/uls-upgrade O=$Y/uls-review K=$Y/uls-recheck
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-recheck-replay.XXXXXX")
(cd "$K" && sha256sum --quiet -c SHA256SUMS)
bash "$K/replay.sh" | diff -u "$K/results.txt" -
for f in matrix changed missing; do cmp "$K/$f.json" "$W/$f.json"; done
```

The [matrix](matrix.json) records study, language, reader, control,
command, status and output. The [changed](changed.json) and
[missing](missing.json) policy results record language, control,
command, status and output for the new reader on R339 publications.
Restoring records is an isolated reader fixture only. Verify
ownership and inactivity before scratch cleanup.
