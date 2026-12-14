#!/usr/bin/env bash
set -euo pipefail
day=docs/research/2026-12-14
bash "$day/sg28/setup.sh"
cp "$day/sg28/"{start.sh,refactor.py,pin.rs,step.json} "$day"/sg35/{criterion,lifecycle}.py "$day/sg34/"{compare,vectors}.py "$day/sg33/writers.py" "$day/sg32/inspect_mir.py" "$TRIAL/"
tar -xOf "$day/sg33/receipts.tar.xz" sg33/original.mir > "$TRIAL/control.mir"
bash "$day/sg20/container.sh" bash start.sh
bash "$day/sg20/container.sh" python3 /trial/lifecycle.py
cp "$day/sg35/verify.py" "$TRIAL/"
bash "$day/sg20/container.sh" python3 /trial/verify.py
cp "$TRIAL/trusted.json" "$TRIAL/results/sg35/"
for name in baseline.metrics baseline.tests pinned.tests candidate.metrics candidate.tests plan.log; do
    cp "$TRIAL/results/$name" "$TRIAL/results/sg35/"
done
