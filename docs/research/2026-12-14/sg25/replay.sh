#!/bin/bash
# From the repository root with TRIAL set to a new absolute scratch directory.
set -euo pipefail
d=${TRIAL:?set TRIAL}
[[ "$d" = /* ]]
mkdir "$d"
mkdir -p "$d"/{cargo,src,tests,results}
day=docs/research/2026-12-14
pin=740311d9f26c6e95921c6c1da80b302cf5d0e653
git show "$pin:native/src/stream_monitor.rs" > "$d/original.rs"
git show "$pin:native/tests/stream_monitor.rs" > "$d/tests/stream_monitor.rs"
cp "$d/original.rs" "$d/src/stream_monitor.rs"
echo 'pub mod stream_monitor;' > "$d/src/lib.rs"
cp "$day/sg22/main.rs" "$d/src/"
cp "$day/sg22/Cargo.lock.example" "$d/Cargo.lock"
sed -n '/^\[package\]/,/^TOML$/{ /^TOML$/!p; }' "$day/sg22/replay.sh" > "$d/Cargo.toml"
cp "$day/sg22/panel.py" "$d/previous.py"
cp "$day/sg22/receipt.json" "$d/previous.json"
cp "$day/sg25"/{protocol.md,panel.py,observe.py,qualify.py} "$d/"
(cd "$d" && sha256sum original.rs protocol.md panel.py observe.py qualify.py previous.py src/main.rs > results/inputs.sha256)
cp "$(command -v cargo-nextest)" "$d/cargo-nextest"
(cd "$d" && sha256sum -c "$OLDPWD/$day/sg20/pins.sha256" --ignore-missing)
SG20_NET=bridge bash "$day/sg20/container.sh" cargo fetch --locked
bash "$day/sg20/container.sh" bash -ec '
date -u -Is > results/start
python3 qualify.py
date -u -Is > results/end'
