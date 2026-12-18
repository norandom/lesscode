# Replay the native history audit

From the repository root in Bash, use Docker and the
[pinned offline image](../../2026-12-17/uls-receivers/run.sh).
The [audit](audit.py) reads saved Git bundles, command results,
private records and worker outputs. It does not rerun project code.

```bash
set -euo pipefail
export R=$PWD/docs/research/2026-12-17 Y=$PWD/docs/research/2026-12-18
export P=$R/uls-receivers Q=$R/uls-unseen
export O=$Y/uls-review K=$Y/uls-automatic
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-automatic-audit.XXXXXX")
bash "$K/replay.sh" | diff -u "$K/audit.txt" -
```

Check ownership and inactivity before scratch cleanup. The inner
manifest covers logs, working file hashes, historical and candidate
receipts and private selection data. The [kit manifest](SHA256SUMS)
also covers controller, engine overlay and adapter pins.

## Historical setup and execution

See the [protocol](protocol.md) for frozen limits and
[R339](../uls-review/README.md) for prerequisites. Use fresh scratch
and a separate writable kit copy. The trial requires the earlier
retained tools. Setup alone fetches previously pinned dependencies.
Project commands run inside disposable offline containers. A live
repeat produces new timings and attempt identities.

```bash
export L=$PWD/docs/research/2026-12-16
export I=$Y/uls-invocation J=$Y/uls-generated Z=$Y/uls-resolution V=$Y/uls-collection
export G=$R/uls-grammar E=$R/uls-entry B=$R/uls-binding D=$R/uls-receipt
export T=$R/uls-selection N=$R/uls-native F=$R/uls-discovery U=$R/uls-transfer
export NODE=$HOME/.nvm/versions/node/v24.22.1/bin/node
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-automatic-live.XXXXXX")
export A=$W/source/native/src/step
trial(){ K="$W/kit" bash "$P/run.sh" "$@"; }
bash "$K/setup.sh"
python3 "$K/wire.py"
trial sh /kit/build.sh
trial sh /kit/test.sh
bash "$K/run.sh"
```

Check every target log. The [controller](live.py) creates fixture
branches outside the measured commands and saves each checkout
before and after the command. The [native code](replay.rs) reads the
historical commit and runs the existing comparison on exported trees.
Git-private observations may change. Explicit record is a separate
command that writes outputs. Only the fixture commits publication.

The JS controller initially expected a review error on the altered
history. The existing mixed-change check rejected it earlier. Only
for this recorded interruption use [resume.py](resume.py), which
first verifies the refusal and the same original candidate. The
subsequent deliberate process interruption tests invalidation.

```bash
cp "$K/resume.py" "$W/routed/"
K="$W/routed" bash "$P/run.sh" python3 -Bu /kit/resume.py js > "$W/js-resume.log" 2>&1
bash "$K/collect.sh"
trial timeout 90 python3 -Bu /kit/audit.py
```

Use the [collector](collect.sh) only in the new kit. The archival
audit command above checks a second extraction independently.
