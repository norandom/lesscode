#!/usr/bin/env bash
# From the project root using a fresh absolute TRIAL under ~/.cache/lesscode.
set -euo pipefail
s=docs/research/2026-12-15
root=${TRIAL:?}
mkdir "$root"
date -u +%FT%TZ > "$root/start"
sha256sum "$s/sg52/protocol.md" > "$root/freeze.sha256"
export TRIAL=$root/run
w=$TRIAL/sg46
timeout 900 bash "$s/sg49/setup.sh" > "$root/setup.log" 2>&1
timeout 900 bash "$s/sg52/build.sh"
bash "$s/sg49/prepare.sh"
mkdir "$w/out"
cp "$s/sg52/before.py" "$w/"
timeout 900 bash "$s/sg52/verifier.sh"
bash "$s/sg49/replay.sh"
bash "$s/sg52/run.sh"
bash "$s/sg52/collect.sh"
