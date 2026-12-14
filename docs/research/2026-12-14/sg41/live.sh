#!/usr/bin/env bash
set -euo pipefail
day=docs/research/2026-12-14
d=${TRIAL:?}
r="$d/results/sg39"
cp "$day/sg41/bridge.py" "$d/lifecycle.py"
bash "$day/sg20/container.sh" python3 -B check.py pair > "$r/pair.log" 2>&1
bash "$day/sg40/finish.sh"
