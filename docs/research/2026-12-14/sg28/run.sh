#!/bin/bash
set -euo pipefail
d=${TRIAL:?set TRIAL}
day=docs/research/2026-12-14
cp "$day/sg28"/{start.sh,refactor.py,pin.rs,step.json,finish.sh,criterion.py,audit.sh} "$d/"
for phase in start finish audit; do
    bash "$day/sg20/container.sh" bash "$phase.sh"
done
