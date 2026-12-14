#!/bin/bash
set -euo pipefail
day=docs/research/2026-12-14
d=${TRIAL:?set TRIAL}
(cd "$d" && sha256sum -c results/streams.sha256)
cp "$day/sg22/panel.py" "$day/sg23/score.py" "$d/"
cp "$day/sg22/receipt.json" "$d/qualification.json"
bash "$day/sg20/container.sh" python3 score.py
