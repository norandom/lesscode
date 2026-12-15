#!/usr/bin/env bash
# Historical reproduction. The calendar run here uses the old executable.
set -euo pipefail
day=docs/research/2026-12-14
s=docs/research/2026-12-15/sg44
bash "$day/sg42/run.sh"
bash "$day/sg43/run.sh"
bash "$s/build.sh"
bash "$s/exercise.sh"
bash "$s/collect.sh"
