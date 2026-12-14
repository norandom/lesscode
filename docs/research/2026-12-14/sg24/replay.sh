#!/bin/bash
# From the repository root with TRIAL set to an unused absolute directory.
set -euo pipefail
d=${TRIAL:?set TRIAL}
[[ "$d" = /* ]]
mkdir "$d"
mkdir -p "$d"/{cargo,src/bin,tests}
day=docs/research/2026-12-14
pin=740311d9f26c6e95921c6c1da80b302cf5d0e653
git show "$pin:native/src/stream_monitor.rs" > "$d/original.rs"
git show "$pin:native/tests/stream_monitor.rs" > "$d/tests/stream_monitor.rs"
cp "$d/original.rs" "$d/src/stream_monitor.rs"
echo 'pub mod stream_monitor;' > "$d/src/lib.rs"
cp "$day/sg22/main.rs" "$d/src/"
cp "$day/sg24/lines.rs" "$d/src/bin/lines.rs"
cp "$day/sg22/Cargo.lock.example" "$d/Cargo.lock"
sed -n '/^\[package\]/,/^TOML$/{ /^TOML$/!p; }' "$day/sg22/replay.sh" > "$d/Cargo.toml"
tar -xJf "$day/sg23/receipts.tar.xz" -C "$d" results/streams.jsonl results/streams.sha256
(cd "$d" && sha256sum -c results/streams.sha256)
cp "$day/sg22/panel.py" "$day/sg24/diagnose.py" "$d/"
cp "$day/sg22/receipt.json" "$d/qualification.json"
cp "$(command -v cargo-nextest)" "$d/cargo-nextest"
(cd "$d" && sha256sum -c "$OLDPWD/$day/sg20/pins.sha256" --ignore-missing)
SG20_NET=bridge bash "$day/sg20/container.sh" cargo fetch --locked
bash "$day/sg20/container.sh" bash -ec '
date -u -Is > results/diagnosis.start
python3 diagnose.py
date -u -Is > results/diagnosis.end'
