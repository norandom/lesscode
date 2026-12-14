#!/bin/bash
set -euo pipefail
d=${TRIAL:?set TRIAL}
day=docs/research/2026-12-14
cp "$day/sg27"/{prepare.py,compile.sh,dictionary.cc,proof.sh,widths.sh} "$d/"
cp "$day/sg27/lower.rs" "$d/driver/src/main.rs"
cp docs/research/2026-12-13/sg10/model.smt2 "$d/manual.smt2"
cp "$day/sg22/Cargo.lock.example" "$d/driver/Cargo.lock"
sed -n '/^\[package\]/,/^TOML$/{ /^TOML$/!p; }' "$day/sg22/replay.sh" > "$d/driver/Cargo.toml"
SG20_NET=bridge bash "$day/sg20/container.sh" cargo fetch --locked --manifest-path driver/Cargo.toml
bash "$day/sg20/container.sh" bash widths.sh
bash "$day/sg20/container.sh" bash compile.sh
bash "$day/sg20/container.sh" bash proof.sh
