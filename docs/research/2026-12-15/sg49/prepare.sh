#!/usr/bin/env bash
set -euo pipefail
s=docs/research/2026-12-15/sg49
container=docs/research/2026-12-14/sg20/container.sh
d=${TRIAL:?}
w=$d/sg46
cp "$s/probe.py" "$w/"
export TRIAL=$w
bash "$container" python3 -B probe.py > "$w/results/probe.log" 2>&1
python3 -B "$s/compare.py" "$d"
bash "$container" bash -ec 'cd reply
timeout 900 core step plan --config /trial/results/config.json --work /trial/plan-work --out /trial/results/plan.json' > "$w/results/plan.log" 2>&1
python3 -B "$s/compare.py" "$d"
