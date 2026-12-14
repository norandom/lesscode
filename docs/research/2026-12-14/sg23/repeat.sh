#!/bin/bash
set -euo pipefail
d=${TRIAL:?set TRIAL}
day=docs/research/2026-12-14
(cd "$d" && sha256sum -c results/streams.sha256)
mv "$d/results" "$d/first"
mkdir -p "$d/results/queries"
bash "$day/sg23/generate.sh"
cmp "$d/first/streams.jsonl" "$d/results/streams.jsonl"
diff -qr "$d/first/queries" "$d/results/queries"
