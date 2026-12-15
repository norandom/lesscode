#!/usr/bin/env bash
set -euo pipefail
day=docs/research/2026-12-14
s=docs/research/2026-12-15/sg44
d=${TRIAL:?}
mkdir -p "$d/verifier/src/bin/verify" "$d/results/sg44"
# Reuse unchanged SG41 functions. The old directory, ledger and inventory stay out.
sed -n '2,11p; /^fn \(require\|git\|revision\|digest\|regular\|line\|verified\|entry\|civil_date\|tree\|main\)(/,/^}/p' "$day/sg41/lifecycle.rs" > "$d/verifier/src/bin/verify/shared.rs"
cp "$s/verify.rs" "$d/verifier/src/bin/verify/main.rs"
bash "$day/sg20/container.sh" cargo build --locked --offline --manifest-path verifier/Cargo.toml --bin verify > "$d/results/sg44/build.log" 2>&1
