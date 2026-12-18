# Replay the worker collection study

From the repository root use the pinned Linux image and Bash.
The audit reads the archived inputs and Git histories. It does
not rebuild or repeat an outcome. Use a fresh directory.

```bash
set -euo pipefail
export L=$PWD/docs/research/2026-12-16 R=$PWD/docs/research/2026-12-17
y=$PWD/docs/research/2026-12-18
export P=$R/uls-receivers Q=$R/uls-unseen J=$y/uls-generated
export Z=$y/uls-resolution K=$y/uls-collection
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-collection-audit.XXXXXX")
bash "$K/replay.sh" | diff -u "$K/audit.txt" -
```

## Historical live procedure

See the [protocol](protocol.md) and [input prerequisites](../uls-resolution/README.md).
The following commands describe the recorded run. Use separate
scratch. Record failures separately. Do not retry a recorded result.
Only setup fetches the previously pinned packages. The native
overlay applies to the isolated export. The pinned container runs
each trial without a network.

```bash
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-collection-live.XXXXXX")
export G=$R/uls-grammar E=$R/uls-entry B=$R/uls-binding D=$R/uls-receipt
export T=$R/uls-selection N=$R/uls-native F=$R/uls-discovery U=$R/uls-transfer
export NODE=$HOME/.nvm/versions/node/v24.22.1/bin/node
export A=$W/source/native/src/step
trial(){ K="$W/kit" bash "$P/run.sh" "$@"; }
bash "$K/setup.sh"
python3 "$K/wire.py"
trial sh /kit/build.sh
trial sh /kit/test.sh
bash "$K/prepare.sh"
(cd "$W"; sha256sum --quiet -c "$K/live.sha256")
trial python3 -Bu /kit/live.py java
trial python3 -Bu /kit/live.py js
```

The JS harness halted when it selected the unchanged branch.
Only for that exact state use the documented correction below.
The original independent Rust and resumed JS sessions overlapped.
The commands here show them sequentially. IDs, clocks, ordering
of unrelated tests and duration can vary.

```bash
for l in ts py rs; do trial python3 -Bu /kit/live.py "$l"; done
bash "$K/resume.sh" | diff -u "$K/resume.sha256" -
K="$W/resume" bash "$P/run.sh" python3 -Bu /kit/live.py js
cp "$K/audit.py" "$W/kit/"
trial timeout 60 python3 -Bu /kit/audit.py
```

Run [collection](collect.sh) only with a writable kit copy for a
new set of results. Validate hashes and scratch ownership before cleanup.
