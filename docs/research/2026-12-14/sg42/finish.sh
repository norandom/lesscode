#!/usr/bin/env bash
set -euo pipefail
day=docs/research/2026-12-14
s="$day/sg42"
d=${TRIAL:?}
r="$d/results/sg39"
e="$d/results/sg42"
container="$day/sg20/container.sh"
cp "$s/interleave.py" "$d/"
date -u -Is > "$e/times"
bash "$container" python3 -B interleave.py > "$r/retry.log" 2>&1
bash "$container" python3 -B challenge.py retry >> "$r/retry.log" 2>&1
bash "$day/sg40/collect.sh" > "$e/audit.log" 2>&1
bash "$container" python3 -B matrix.py > "$e/matrix.log" 2>&1
bash "$container" bash calendar.sh > "$e/calendar.log" 2>&1
date -u -Is >> "$e/times"
