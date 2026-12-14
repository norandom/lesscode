#!/usr/bin/env bash
set -euo pipefail
day=docs/research/2026-12-14
bash "$day/sg28/setup.sh"
cp "$day"/sg31/{derive,trial,panel}.py "$day/sg28/refactor.py" "$TRIAL/"
bash "$day/sg20/container.sh" python3 /trial/trial.py
bash "$day/sg20/container.sh" python3 /trial/panel.py
