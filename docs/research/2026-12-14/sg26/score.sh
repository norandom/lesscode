#!/bin/bash
set -euo pipefail
day=docs/research/2026-12-14
d=${TRIAL:?set TRIAL}
(cd "$d" && sha256sum -c results/streams.sha256)
cp "$day/sg22/panel.py" "$d/previous.py"
cp "$day/sg25"/{panel.py,qualification.json} "$day/sg26/score.py" "$d/"
bash "$day/sg20/container.sh" python3 score.py
