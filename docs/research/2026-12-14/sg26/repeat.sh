#!/bin/bash
set -euo pipefail
d=${TRIAL:?set TRIAL}
day=docs/research/2026-12-14
(cd "$d" && sha256sum -c results/streams.sha256)
mv "$d/results" "$d/first"
mkdir -p "$d/results/queries"
bash "$day/sg26/generate.sh"
cmp "$d/first/streams.jsonl" "$d/results/streams.jsonl"
diff -qr "$d/first/queries" "$d/results/queries"
mv "$d/results" "$d/repeat"
mkdir -p "$d/results/queries"
cp "$day/sg26/check_control.py" "$d/"
bash "$day/sg20/container.sh" python3 check_control.py
mv "$d/results" "$d/reference"
mv "$d/first" "$d/results"
