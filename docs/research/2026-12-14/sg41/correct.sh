#!/usr/bin/env bash
# Run after the live validation in the same scratch folder.
set -euo pipefail
day=docs/research/2026-12-14
s="$day/sg41"
d=${TRIAL:?}
e="$d/results/sg41"
container="$day/sg20/container.sh"
cp "$d/receipts.tar.xz" "$e/live.tar.xz"
cp "$s/lifecycle.rs" "$d/verifier/src/bin/"
bash "$container" cargo build --locked --offline --manifest-path verifier/Cargo.toml --bin lifecycle > "$e/rebuild.log" 2>&1
mv "$d/calendar/case" "$d/calendar/initial"
bash "$container" bash calendar.sh > "$e/calendar.log"
bash "$container" python3 -B matrix.py > "$e/fresh.log"
mv "$d/matrix" "$d/matrix-fresh"
mv "$d/results/sg39" "$d/results/sg39-live"
tar xf "$day/sg40/receipts.tar.xz" -C "$d/results"
bash "$container" python3 -B matrix.py > "$e/archive.log"
cmp "$e/archive.log" "$e/matrix.log"
cat "$e/calendar.log"
tail -1 "$e/fresh.log"
tail -1 "$e/archive.log"
