#!/usr/bin/env bash
# Standalone replay from the repository root with a fresh absolute TRIAL.
set -euo pipefail
s=docs/research/2026-12-15
root=${TRIAL:?}
mkdir "$root"
sha256sum "$s/sg55/protocol.md" > "$root/freeze.sha256"
date -u +%FT%TZ > "$root/start"
export TRIAL=$root/run
w=$TRIAL/sg46
timeout 900 bash "$s/sg49/setup.sh" > "$root/setup.log" 2>&1
timeout 900 bash "$s/sg54/control.sh"
mkdir "$w/out" "$w/live" "$root/unused"
mv "$w"/{criterion.py,lower.py,tree_sitter,tree_sitter_rust,parser.zip,rust.zip} "$root/unused/"
timeout 900 bash "$s/sg55/build.sh"
cp "$s/sg55/model_test.py" "$w/"
TRIAL="$w" bash docs/research/2026-12-14/sg20/container.sh python3 -Bu model_test.py > "$w/out/model.log" 2>&1
bash "$s/sg55/check.sh"
bash "$s/sg55/collect.sh"
