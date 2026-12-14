#!/bin/bash
# Run from repository root with TRIAL set to an unused absolute directory.
set -euo pipefail
day=$PWD/docs/research/2026-12-14
d=${TRIAL:?set TRIAL}
[[ "$d" = /* ]]
mkdir "$d"
mkdir -p "$d"/{cargo,src,gen/src,results/queries}
date -u -Is >"$d/results/setup.start"
git archive 48010b5 native model tools/guide-optimizer | tar xf - -C "$d/src"
git show cc12f5d:docs/experiments/state-consolidation/reply-machine/harness.rs >"$d/harness.rs"
cp "$day/sg20/Cargo.toml.example" "$d/gen/Cargo.toml"
cp "$day/sg20/Cargo.lock.example" "$d/gen/Cargo.lock"
cp "$day/sg20"/{main.rs,prepare.py,adapter_probe.rs,with-adapter.sh} "$d/"
cp "$d/main.rs" "$d/gen/src/"
cp "$day/sg21"/{protocol.md,setup.sh} "$d/"
cp "$(command -v cargo-nextest)" "$d/cargo-nextest"
curl -fsSL https://deb.debian.org/debian/pool/main/z/z3/z3_4.8.12-3.1_amd64.deb -o "$d/z3.deb"
(cd "$d" && sha256sum -c "$day/sg20/pins.sha256" --ignore-missing)
dpkg-deb -x "$d/z3.deb" "$d/z3"
(cd "$d" && sha256sum -c "$day/sg20/pins.sha256")
SG20_NET=bridge bash "$day/sg20/container.sh" bash -ec '
cargo fetch --locked --manifest-path src/tools/guide-optimizer/Cargo.toml --target x86_64-unknown-linux-gnu
cargo fetch --locked --manifest-path gen/Cargo.toml --target x86_64-unknown-linux-gnu' >"$d/results/fetch.log" 2>&1
bash "$day/sg20/container.sh" bash -ec '
{
rustc -Vv
cargo -V
cargo nextest --version
z3/usr/bin/z3 -version
python3 --version
} >results/versions
cp src/tools/guide-optimizer/src/adapter.rs original.rs
sha256sum protocol.md setup.sh main.rs prepare.py adapter_probe.rs harness.rs with-adapter.sh original.rs src/tools/guide-optimizer/Cargo.lock gen/Cargo.lock >results/setup.sha256
date -u -Is >results/build.start
cargo nextest run --locked --manifest-path src/tools/guide-optimizer/Cargo.toml >results/suite-clean.log 2>&1
date -u -Is >results/clean.end
cargo build --manifest-path gen/Cargo.toml --locked >results/build.log 2>&1
date -u -Is >results/build.end'
