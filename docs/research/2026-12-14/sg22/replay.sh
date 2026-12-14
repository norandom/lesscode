#!/bin/bash
# From the repository root, set TRIAL to a new absolute scratch directory.
set -euo pipefail
d=${TRIAL:?set TRIAL}
[[ "$d" = /* ]]
mkdir "$d"
mkdir -p "$d"/{cargo,src,tests}
src=740311d9f26c6e95921c6c1da80b302cf5d0e653
day=docs/research/2026-12-14
git show "$src:native/src/stream_monitor.rs" > "$d/original.rs"
git show "$src:native/tests/stream_monitor.rs" > "$d/tests/stream_monitor.rs"
cp "$day/sg22/Cargo.lock.example" "$d/Cargo.lock"
cp "$d/original.rs" "$d/src/stream_monitor.rs"
echo 'pub mod stream_monitor;' > "$d/src/lib.rs"
cp "$day/sg22/main.rs" "$d/src/"
cp "$day/sg22"/{panel.py,qualify.py} "$d/"
cp "$(command -v cargo-nextest)" "$d/cargo-nextest"
cat > "$d/Cargo.toml" <<'TOML'
[package]
name = "lesscode-core"
version = "0.1.0"
edition = "2021"
[dependencies]
serde = { version = "=1.0.229", features = ["derive"] }
serde_json = "=1.0.154"
TOML
SG20_NET=bridge bash "$day/sg20/container.sh" cargo fetch --locked
bash "$day/sg20/container.sh" python3 qualify.py > "$d/receipt.json"
cat "$d/receipt.json"
