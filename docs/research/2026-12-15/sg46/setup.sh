#!/usr/bin/env bash
# From the project root using TRIAL after SG44.
set -euo pipefail
day=docs/research/2026-12-14
s=docs/research/2026-12-15/sg46
d=${TRIAL:?}
w=$d/sg46
mkdir "$w"
mkdir "$w"/{results,proofs}
cp -r "$d"/{cargo,bin,core,cargo-nextest,glibc,solver,criterion.py,lower.py,parser.zip,rust.zip,tree_sitter,tree_sitter_rust} "$w/"
cp "$s/discover.rs" "$d/verifier/src/bin/"
bash "$day/sg20/container.sh" cargo build --locked --offline --manifest-path verifier/Cargo.toml --bin discover > "$w/results/build.log" 2>&1
cp "$d/verifier/target/debug/discover" "$w/"
cp "$d-archive"/{specimen.bundle,config.json,plan.json,step.json,tools.sha256} "$w/"
cd "$w"
sha256sum --quiet -c tools.sha256
git clone -q -b main specimen.bundle reply
git -C reply config user.name Study
git -C reply config user.email study@localhost
