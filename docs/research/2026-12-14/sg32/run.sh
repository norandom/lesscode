#!/usr/bin/env bash
set -euo pipefail
day=docs/research/2026-12-14
bash "$day/sg28/setup.sh"
cp "$day"/sg32/{inspect_mir,trial}.py "$day/sg28/refactor.py" "$TRIAL/"
bash "$day/sg20/container.sh" python3 /trial/trial.py
python3 -B "$day/sg32/audit.py" "$TRIAL/results/sg32"
