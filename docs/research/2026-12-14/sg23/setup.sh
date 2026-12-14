#!/bin/bash
# From the repository root with TRIAL set to an unused absolute directory.
set -euo pipefail
d=${TRIAL:?set TRIAL}
[[ "$d" = /* ]]
mkdir "$d"
mkdir -p "$d"/{cargo,src,tests,queue/src,results/queries}
day=docs/research/2026-12-14
pin=740311d9f26c6e95921c6c1da80b302cf5d0e653
git show "$pin:native/src/stream_monitor.rs" > "$d/original.rs"
git show "$pin:native/tests/stream_monitor.rs" > "$d/tests/stream_monitor.rs"
cp "$d/original.rs" "$d/src/stream_monitor.rs"
echo 'pub mod stream_monitor;' > "$d/src/lib.rs"
cp "$day/sg22/main.rs" "$d/src/"
cp "$day/sg22/Cargo.lock.example" "$d/Cargo.lock"
sed -n '/^\[package\]/,/^TOML$/{ /^TOML$/!p; }' "$day/sg22/replay.sh" > "$d/Cargo.toml"
cp "$day/sg20/Cargo.toml.example" "$d/queue/Cargo.toml"
cp "$day/sg20/Cargo.lock.example" "$d/queue/Cargo.lock"
cp "$day/sg23/queue.rs" "$d/queue/src/main.rs"
cp "$(command -v cargo-nextest)" "$d/cargo-nextest"
curl -fsSL https://deb.debian.org/debian/pool/main/z/z3/z3_4.8.12-3.1_amd64.deb -o "$d/z3.deb"
dpkg-deb -x "$d/z3.deb" "$d/z3"
(cd "$d" && sha256sum -c "$OLDPWD/$day/sg20/pins.sha256")
SG20_NET=bridge bash "$day/sg20/container.sh" bash -ec '
for manifest in Cargo.toml queue/Cargo.toml; do
    cargo fetch --locked --manifest-path "$manifest" --target x86_64-unknown-linux-gnu
done'
bash "$day/sg20/container.sh" bash -ec '
cargo build --locked --manifest-path queue/Cargo.toml
for v in clean training; do
    if [[ $v = training ]]; then
        sed -i "/all_sinks.extend(cand_by_sink.keys().copied());/d" src/stream_monitor.rs
    fi
    cargo nextest run --locked --test stream_monitor
    cargo build --locked
    cp target/debug/lesscode-core "$v"
done'
