#!/usr/bin/env bash
set -euo pipefail
day=docs/research/2026-12-14
bash "$day/sg28/setup.sh"
cp "$day/sg28/"{start.sh,refactor.py,pin.rs,step.json} "$day/sg35/criterion.py" "$day/sg34/"{compare,vectors}.py "$day/sg33/writers.py" "$day/sg32/inspect_mir.py" "$day/sg36/"{campaign,admission}.py "$TRIAL/"
tar -xOf "$day/sg33/receipts.tar.xz" sg33/original.mir > "$TRIAL/control.mir"
tar -xOf "$day/sg33/receipts.tar.xz" sg33/clean.mir > "$TRIAL/candidate-control.mir"
tar -xOf "$day/sg35/receipts.tar.xz" sg35/trusted.json > "$TRIAL/trusted.json"
tar -xOf "$day/sg35/receipts.tar.xz" sg35/step.json > "$TRIAL/prior-step.json"
bash "$day/sg20/container.sh" bash start.sh
bash "$day/sg20/container.sh" python3 /trial/campaign.py
python3 "$day/sg36/inventory.py" "$TRIAL"
cp "$day/sg36/recovery.py" "$TRIAL/"
bash "$day/sg20/container.sh" python3 /trial/recovery.py
python3 -B "$day/sg36/audit.py" "$TRIAL/results/sg36"
