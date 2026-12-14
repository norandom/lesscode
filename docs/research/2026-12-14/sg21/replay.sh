#!/bin/bash
# At the repository root with TRIAL set to a new absolute Linux directory.
set -euo pipefail
day=docs/research/2026-12-14
bash "$day/sg21/setup.sh"
bash "$day/sg21/generate.sh"
bash "$day/sg20/container.sh" python3 adapter.py clean
bash "$day/sg21_score/replay.sh"
cp "$day/sg21/training_replay.py" "$TRIAL/"
bash "$day/sg20/container.sh" python3 training_replay.py
python3 "$day/sg21_score/audit.py" "$TRIAL/results" > "$TRIAL/results/held-out-audit.json"
