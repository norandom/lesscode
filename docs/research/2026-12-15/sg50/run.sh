#!/usr/bin/env bash
set -euo pipefail
s=docs/research/2026-12-15/sg50
d=${TRIAL:?}
cp "$s"/{capture,exercise}.py "$d/"
(cd "$d" && sha256sum --quiet -c out/runtime.sha256 && cd results && sha256sum --quiet -c SUMS)
bash docs/research/2026-12-14/sg20/container.sh python3 -Bu exercise.py > "$d/out/decisions.log" 2>&1
