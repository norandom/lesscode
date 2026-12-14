#!/bin/bash
set -euo pipefail
d=${TRIAL:?set TRIAL to a new absolute scratch directory}
[[ "$d" = /* ]]
mkdir "$d"
mkdir -p "$d"/{cargo,src/src,src/tests,bin,results}
day=docs/research/2026-12-14
old=docs/research/2026-12-13
pin=740311d9f26c6e95921c6c1da80b302cf5d0e653
git show "$pin:native/src/stream_monitor.rs" > "$d/src/src/stream_monitor.rs"
git show "$pin:native/tests/stream_monitor.rs" > "$d/src/tests/stream_monitor.rs"
echo 'pub mod stream_monitor;' > "$d/src/src/lib.rs"
cp "$day/sg22/main.rs" "$d/src/src/"
cp "$day/sg22/Cargo.lock.example" "$d/src/Cargo.lock"
sed -n '/^\[package\]/,/^TOML$/{ /^TOML$/!p; }' "$day/sg22/replay.sh" > "$d/src/Cargo.toml"
cp "$(command -v lesscode-core)" "$(command -v cargo-nextest)" "$d/bin/"
cp "$old/sg11/core" "$d/core"
cp "$d/bin/cargo-nextest" "$d/cargo-nextest"
curl -fsSL https://deb.debian.org/debian/pool/main/g/glibc/libc6_2.41-12+deb13u5_amd64.deb -o "$d/libc.deb"
curl -fsSL https://deb.debian.org/debian/pool/main/z/z3/z3_4.8.12-3.1_amd64.deb -o "$d/z3.deb"
(cd "$d" && sha256sum -c "$OLDPWD/$old/sg11/inputs.sha256")
dpkg-deb -x "$d/libc.deb" "$d/glibc"
dpkg-deb -x "$d/z3.deb" "$d/solver"
tar xf "$day/sg23/receipts.tar.xz" -C "$d" results/streams.jsonl results/streams.sha256
(cd "$d" && sha256sum -c results/streams.sha256)
SG20_NET=bridge bash "$day/sg20/container.sh" cargo fetch --locked --manifest-path src/Cargo.toml
