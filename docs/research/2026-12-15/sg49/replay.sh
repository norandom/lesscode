#!/usr/bin/env bash
set -euo pipefail
s=docs/research/2026-12-15
w=${TRIAL:?}/sg46
cp "$s/sg49/replay.py" "$w/"
# Import only the unchanged SG46 proof and verdict scoring routines.
sed -n '1,/^def preflight()/{ /^def preflight()/!p; }; /^def proof(/,/^def check(/{ /^def check(/!p; }; /^def score(/,/^if __name__/{ /^if __name__/!p; }' "$s/sg46/check.py" > "$w/check.py"
TRIAL="$w" bash docs/research/2026-12-14/sg20/container.sh python3 -B replay.py > "$w/results/checks.log" 2>&1
