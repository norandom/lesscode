#!/usr/bin/env bash
set -euo pipefail
day=docs/research/2026-12-14
bash "$day/sg28/setup.sh"
cp "$day"/sg37/{criterion,trial}.py "$day/sg34/"{compare,vectors}.py "$day/sg33/writers.py" "$day/sg32/inspect_mir.py" "$TRIAL/"
tar -xOf "$day/sg33/receipts.tar.xz" sg33/original.mir > "$TRIAL/control.mir"
tar -xOf "$day/sg35/receipts.tar.xz" sg35/trusted.json > "$TRIAL/trusted.json"
tar -xf "$day/sg36/receipts.tar.xz" -C "$TRIAL" sg36/specimen.bundle sg36/results.json sg36/clear-findings.ordinary.verdict.json
bash "$day/sg20/container.sh" python3 /trial/trial.py
python3 -B "$day/sg37/audit.py" "$TRIAL/results/sg37"
