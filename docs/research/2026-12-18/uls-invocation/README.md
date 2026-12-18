# Replay the ordinary invocation study

From the repository root with Bash, Docker and the
[pinned image](../../2026-12-17/uls-receivers/run.sh), use fresh
scratch under the Lesscode cache. This checks archived results
without building or running another specimen.

```bash
set -euo pipefail
export L=$PWD/docs/research/2026-12-16 R=$PWD/docs/research/2026-12-17
y=$PWD/docs/research/2026-12-18
export P=$R/uls-receivers Q=$R/uls-unseen J=$y/uls-generated
export Z=$y/uls-resolution V=$y/uls-collection K=$y/uls-invocation
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-invocation-audit.XXXXXX")
bash "$K/replay.sh" | diff -u "$K/audit.txt" -
```

## Historical live procedure

See the [protocol](protocol.md) for the frozen boundaries and
[R335](../uls-collection/README.md) for prerequisites. Each helper
is part of an isolated prototype. Only setup retrieves previously
pinned packages. Use separate scratch and a writable kit copy for
a new evidence set. The container runs two sequences with a shared
limit of two CPUs and 2 GiB. Review every target log and assertion
even if the outer script succeeds.

```bash
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-invocation-live.XXXXXX")
export G=$R/uls-grammar E=$R/uls-entry B=$R/uls-binding D=$R/uls-receipt
export T=$R/uls-selection N=$R/uls-native F=$R/uls-discovery U=$R/uls-transfer
export NODE=$HOME/.nvm/versions/node/v24.22.1/bin/node
export A=$W/source/native/src/step
trial(){ K="$W/kit" bash "$P/run.sh" "$@"; }
bash "$K/setup.sh"
cp "$A/check.rs" "$W/before/"
python3 "$K/wire.py"
trial sh /kit/build.sh
trial sh /kit/test.sh
mkdir "$W/prior"
tar xf "$V/records.tar.xz" -C "$W/prior" logs
python3 "$K/prepare.py"
bash "$K/run.sh"
# Only for the original pytest diagnostic failure recorded in the protocol.
python3 "$K/python_fix.py"
(cd "$W"; sha256sum --quiet -c "$K/correction.sha256")
K="$W/corrected" bash "$P/run.sh" python3 -Bu /kit/live.py py
```

The [worker changes](invocation.rs) and [controller](exercise.py)
use the archived Git trees and declarations. The read-only reference
file pins the original test paths, commands, grammar pack, expected
events and reviewed scope. Supplied inputs remain separate from
automatically derived results. Changing the probe code changes the
adapter digest. A fresh binary or script that differs from the
[recorded hashes](live.sha256) needs a separate experiment.

The [collector](collect.sh) writes into K. Use it only in a new
kit copy. Check ownership and inactivity before scratch cleanup.
Run the [audit](audit.py) in a fresh directory for each comparison.
IDs, timing, executable paths and scheduling can vary across live runs.
