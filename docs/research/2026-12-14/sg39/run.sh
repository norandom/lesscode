#!/usr/bin/env bash
# Run from repository root with TRIAL set to a fresh absolute scratch path.
set -euo pipefail
day=docs/research/2026-12-14
s="$day/sg39"
bash "$s/setup.sh"
cp "$s"/{bind,check,challenge,lifecycle}.py "$TRIAL/"
r="$TRIAL/results/sg39"
mkdir "$r"
container="$day/sg20/container.sh"
bash "$container" python3 -B check.py pair > "$r/pair.log" 2>&1
bash "$container" python3 -B challenge.py cases > "$r/cases.log" 2>&1
bash "$container" python3 -B check.py retry > "$r/retry.log" 2>&1
bash "$container" python3 -B challenge.py retry >> "$r/retry.log" 2>&1
bash "$s/collect.sh"
