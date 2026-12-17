# Replay the shared snapshot

Use the [R319 prerequisites](../uls-entry/README.md), Bash at
checkout root and fresh storage. The exported Rust changes in the
[patch](review.diff.xz) layer over that trial. The first preparation
of a comparison directory omitted the source level needed by wire.sh.
Restoring that level preceded the diff and build. No trial ran twice.

```bash
set -euo pipefail
export L=$PWD/docs/research/2026-12-16 R=$PWD/docs/research/2026-12-17
export P=$R/uls-receivers G=$R/uls-grammar E=$R/uls-entry K=$R/uls-snapshot
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-snapshot-review.XXXXXX")
for d in "$K" "$E" "$G" "$L/uls-a" "$L/uls-d"; do (cd "$d"; sha256sum --quiet -c SHA256SUMS); done
mkdir -p "$W"/{cargo/registry,kit,replay/earlier}
cp "$K"/*.py "$W/kit/"
trial(){ K="$W/kit" bash "$P/run.sh" "$@"; }
tar xf "$K/results.tar.xz" -C "$W/replay"
tar xf "$E/results.tar.xz" -C "$W/replay/earlier"
trial sh -ec 'cd replay; python3 -B /kit/audit.py' | diff -u "$K/audit.txt" -
```

For live reproduction set NODE as for R319. The CLI comparison
uses a dev build. The extra review commands use an empty tool path.

```bash
bash "$K/setup.sh"
trial sh /kit/resolve.sh
xzcat "$K/review.diff.xz" | patch -s -p1 -d "$W/source"
(cd "$W"; sha256sum --quiet -c "$K/build-inputs.sha256")
trial sh /kit/build.sh
trial python3 -B /kit/cases.py
(cd "$W"; sha256sum --quiet -c "$K/cases.sha256")
trial sh -ec 'python3 -B /kit/run.py; python3 -B /kit/challenge.py; python3 -B /kit/extra.py'
trial sh /kit/test.sh
trial python3 -B /kit/audit.py | diff -u "$K/audit.txt" -
```

First, repeat and challenge use R319's log layout. Each extra log
line gives label, exit, UTC start and end as epoch seconds, arguments
after tools/core deconvolute and the trial environment. The audit
checks the precise mixed package path change while requiring the
other streams to be identical. See the [limits](protocol.md).
