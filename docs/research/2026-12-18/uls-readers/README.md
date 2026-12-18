# Replay the reader checks

Use Bash, Docker and the [pinned image](../../2026-12-17/uls-receivers/run.sh).
The [script](replay.sh) checks seven archived input histories, the
earlier matrix and the two retained Linux binaries against their
digests. The tools are local research artifacts. The repository
does not distribute them.

```bash
set -euo pipefail
export R=$PWD/docs/research/2026-12-17 Y=$PWD/docs/research/2026-12-18
export P=$R/uls-receivers Q=$R/uls-unseen J=$Y/uls-generated
export Z=$Y/uls-resolution V=$Y/uls-collection I=$Y/uls-invocation
export O=$Y/uls-review RR=$Y/uls-recheck AA=$Y/uls-automatic
export K=$Y/uls-readers
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-readers-audit.XXXXXX")
(cd "$K" && sha256sum --quiet -c SHA256SUMS)
bash "$K/replay.sh" | diff -u "$K/results.txt" -
for f in matrix changed missing; do cmp "$K/$f.json" "$W/$f.json"; done
```

[Main results](matrix.json) list source study, language, reader,
control, command, status and output. [Changed review](changed.json)
and [missing review](missing.json) list study, reader, language,
control, command, status and output. Test restoration applies only
to the disposable clone. Verify ownership and inactivity before
scratch cleanup.
