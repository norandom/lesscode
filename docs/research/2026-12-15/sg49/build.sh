#!/usr/bin/env bash
set -euo pipefail
s=docs/research/2026-12-15/sg49
d=${TRIAL:?}
w=$d/sg46
cp "$s/bind.rs" "$d/verifier/src/bin/"
cp "$s/adapter.sha256" "$w/"
bash docs/research/2026-12-14/sg20/container.sh cargo build --locked --offline --manifest-path verifier/Cargo.toml --bin bind > "$w/results/build49.log" 2>&1
cp "$d/verifier/target/debug/bind" "$w/"
(cd "$w" && sha256sum --quiet -c adapter.sha256)
