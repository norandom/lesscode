# Replay the reader comparison

Use the [offline container](../../2026-12-17/uls-receivers/run.sh)
and the two retained Linux binaries under ~/.cache/lesscode.
[Replay](replay.sh) checks their hashes against the R335 and R337
build logs and checks all five archive manifests. The repository
does not distribute the binaries. A different build would be a
different comparison. From the repository root in Bash, run

```bash
set -euo pipefail
export R=$PWD/docs/research/2026-12-17 Y=$PWD/docs/research/2026-12-18
export P=$R/uls-receivers Q=$R/uls-unseen J=$Y/uls-generated
export Z=$Y/uls-resolution V=$Y/uls-collection I=$Y/uls-invocation
export K=$Y/uls-upgrade
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-upgrade-replay.XXXXXX")
(cd "$K" && sha256sum --quiet -c SHA256SUMS)
bash "$K/replay.sh" | diff -u "$K/results.txt" -
cmp "$K/matrix.json" "$W/matrix.json"
```

Check ownership and inactivity before removing the disposable
directory. Each [matrix](matrix.json) row gives study number,
language, reader, fixture, command, status and combined output.
The fixture restores state only in isolated clones. In a real
checkout run a new check when local selection is missing.
