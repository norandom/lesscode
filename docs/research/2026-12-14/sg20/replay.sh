#!/bin/bash
# From the repository root, set TRIAL to a new absolute Linux experiment directory.
set -eu
day=$PWD/docs/research/2026-12-14/sg20
d=${TRIAL:?set TRIAL}
[[ "$d" = /* ]]
mkdir "$d"
mkdir -p "$d"/{cargo,src,gen/src,results/queries,plain/queries}
git archive 48010b5 native model tools/guide-optimizer | tar xf - -C "$d/src"
harness=docs/experiments/state-consolidation/reply-machine/harness.rs
python3 "$day/prepare.py" "$d/src" "$harness" "$day/adapter_probe.rs"
cp "$day/Cargo.toml.example" "$d/gen/Cargo.toml"
cp "$day/Cargo.lock.example" "$d/gen/Cargo.lock"
cp "$day/main.rs" "$d/gen/src/"
cp "$day/with-adapter.sh" "$d/"
cp "$(command -v cargo-nextest)" "$d/cargo-nextest"
curl -fsSL https://deb.debian.org/debian/pool/main/z/z3/z3_4.8.12-3.1_amd64.deb -o "$d/z3.deb"
(cd "$d" && sha256sum -c "$day/pins.sha256" --ignore-missing)
dpkg-deb -x "$d/z3.deb" "$d/z3"
(cd "$d" && sha256sum -c "$day/pins.sha256")
SG20_NET=bridge bash "$day/container.sh" bash -ec '
cargo fetch --locked --manifest-path src/tools/guide-optimizer/Cargo.toml --target x86_64-unknown-linux-gnu
cargo fetch --locked --manifest-path gen/Cargo.toml --target x86_64-unknown-linux-gnu'
bash "$day/container.sh" bash -ec '
cargo nextest run --locked --manifest-path src/tools/guide-optimizer/Cargo.toml --no-run
cargo build --manifest-path gen/Cargo.toml --locked
z3/usr/bin/z3 -version >results/solver-version
date -u -Is >results/search.start
bash with-adapter.sh results/adapter.log gen/target/debug/sg20-hybrid
date -u -Is >results/search.end'
mkdir -p "$d/scorer" "$d/transfer"
cp "$day"/{score.py,variants.py,certificate.py,guard_transfer.py,routes.py} "$d/scorer/"
for rev in 214c2a1 48010b5; do
    mkdir "$d/transfer/$rev"
    git archive "$rev" model native tools/guide-optimizer | tar xf - -C "$d/transfer/$rev"
done
cp docs/research/2026-12-13/sg2/probe.rs "$d/transfer/"
cp "$harness" "$d/transfer/harness.rs"
ln -s ../z3 "$d/transfer/z3"
bash "$day/container.sh" bash -ec '
python3 scorer/score.py
bash with-adapter.sh results/certificate-adapter.log python3 scorer/certificate.py
python3 scorer/guard_transfer.py
python3 scorer/routes.py ask
python3 scorer/guard_transfer.py
python3 scorer/routes.py verify
bash with-adapter.sh plain/adapter.log gen/target/debug/sg20-hybrid --plain-queue
mv plain results/'
python3 "$day/audit.py" "$d/results" "$d/summary"
python3 "$day/plain_check.py" "$d/results"
