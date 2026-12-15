#!/usr/bin/env bash
# From the repository root, after setup.sh and build.sh.
set -euo pipefail
s=docs/research/2026-12-15
container=docs/research/2026-12-14/sg20/container.sh
w=${TRIAL:?}/sg46
cp "$s"/sg46/{check.py,continue.sh} "$s"/sg47/{controls.sh,probes.sh,replay47.py} "$w/"
export TRIAL=$w
bash "$container" bash controls.sh > "$w/results/controls.log" 2>&1
for pair in scheduled:main regression:regression; do
    git clone -q -b "${pair#*:}" "$w/reply" "$w/${pair%:*}"
done
bash "$container" bash -ec 'cd reply
timeout 900 core step plan --config /trial/results/config.json --work /trial/plan-work --out /trial/results/plan.json' > "$w/results/plan.log" 2>&1
bash "$container" python3 -B replay47.py replay > "$w/results/checks.log" 2>&1
bash "$container" bash continue.sh > "$w/results/continuation.log" 2>&1
date -u
