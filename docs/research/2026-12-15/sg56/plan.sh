#!/usr/bin/env bash
# Inside SG20. Keep the initial seed plan as a calibration.
set -euo pipefail
cd /trial/repo
python3 - <<'PY'
import json
from pathlib import Path
out=Path('/trial/a')
c=json.loads((out/'config.json').read_text())
c['functions']['src/measure.rs']=['above','at_least','verdict','measure']
(out/'scope.json').write_text(json.dumps(c,indent=2))
PY
core step plan --config /trial/a/scope.json --work /trial/full-plan --out /trial/a/threshold-plan.json
