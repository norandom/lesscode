#!/usr/bin/env bash
set -euo pipefail
day=docs/research/2026-12-14
r="$TRIAL/results/sg39"
container="$day/sg20/container.sh"
bash "$container" python3 -B challenge.py cases > "$r/cases.log" 2>&1
bash "$container" python3 -B check.py retry > "$r/retry.log" 2>&1
bash "$container" python3 -B challenge.py retry >> "$r/retry.log" 2>&1
bash "$day/sg40/collect.sh"
