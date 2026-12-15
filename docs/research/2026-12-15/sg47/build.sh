#!/usr/bin/env bash
set -euo pipefail
s=docs/research/2026-12-15/sg47
d=${TRIAL:?}
w=$d/sg46
cp "$s/schedule.rs" "$d/verifier/src/bin/"
bash docs/research/2026-12-14/sg20/container.sh cargo build --locked --offline --manifest-path verifier/Cargo.toml --bin schedule > "$w/results/build47.log" 2>&1
cp "$d/verifier/target/debug/schedule" "$w/"
cp "$s/reply.json" "$w/results/"
