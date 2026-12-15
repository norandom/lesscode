#!/usr/bin/env bash
set -euo pipefail
s=docs/research/2026-12-15
w=${TRIAL:?}/sg46
for path in criterion.py lower.py tree_sitter tree_sitter_rust; do test ! -e "$w/$path"; done
cp "$s"/{sg52/before,sg53/inject,sg54/substitute,sg55/driver}.py "$w/"
cp "$TRIAL/r287/live/3/1.smt2" "$w/clean.smt2"
sed 's/python3 -B replay.py/python3 -Bu driver.py/' "$s/sg49/replay.sh" | bash
# Keep the original scorer and publication matrix, replacing obsolete file names in the hash list.
sed 's/criterion.py lower.py/reference.rs/' "$s/sg51/run.sh" > "$TRIAL/run55.sh"
sed 's|"$s/sg51/run.sh"|"$TRIAL/run55.sh"|' "$s/sg52/run.sh" | bash
