#!/usr/bin/env bash
# Run from the repository root with TRIAL as prepared by SG44.
set -euo pipefail
s=docs/research/2026-12-15/sg46
container=docs/research/2026-12-14/sg20/container.sh
w=${TRIAL:?}/sg46
bash "$s/setup.sh"
cp "$s"/{plan.sh,check.py,continue.sh} "$w/"
TRIAL="$w" bash "$container" bash plan.sh > "$w/results/controls.log" 2>&1
TRIAL="$w" bash "$container" python3 -B check.py > "$w/results/checks.log" 2>&1
TRIAL="$w" bash "$container" bash continue.sh > "$w/results/continuation.log" 2>&1
bash "$s/collect.sh"
