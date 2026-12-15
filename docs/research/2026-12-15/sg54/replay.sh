#!/usr/bin/env bash
# From the project root using a fresh absolute TRIAL under ~/.cache/lesscode.
set -euo pipefail
s=docs/research/2026-12-15
root=${TRIAL:?}
mkdir "$root"
sha256sum "$s/sg54/protocol.md" > "$root/freeze.sha256"
date -u +%FT%TZ > "$root/start"
export TRIAL=$root/run
w=$TRIAL/sg46
timeout 900 bash "$s/sg49/setup.sh" > "$root/setup.log" 2>&1
timeout 900 bash "$s/sg54/control.sh"
timeout 900 bash "$s/sg54/build.sh"
bash "$s/sg49/prepare.sh"
mkdir "$w/out"
cp "$s/sg52/before.py" "$w/"
timeout 900 bash "$s/sg52/verifier.sh"
cp "$s/sg54/substitute.py" "$w/"
bash "$s/sg53/check.sh"
bash "$s/sg52/run.sh"
bash "$s/sg54/collect.sh"
