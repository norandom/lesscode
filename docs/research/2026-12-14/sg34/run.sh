#!/usr/bin/env bash
set -euo pipefail
day=docs/research/2026-12-14
bash "$day/sg28/setup.sh"
cp "$day"/sg34/{vectors,trial}.py "$day/sg33/writers.py" "$day/sg32/inspect_mir.py" "$day/sg28/refactor.py" "$TRIAL/"
tar -xOf "$day/sg33/receipts.tar.xz" sg33/original.mir > "$TRIAL/control.mir"
bash "$day/sg20/container.sh" python3 /trial/trial.py
cp "$day/sg34/compare.py" "$TRIAL/"
bash "$day/sg20/container.sh" python3 /trial/compare.py /trial/results/sg34 /trial/solver/usr/bin/z3
