#!/usr/bin/env bash
# Inside SG20 before applying the first edit.
set -euo pipefail
sha256sum gate bin/lesscode-core cargo-nextest core solver/usr/bin/z3 engine/{Cargo.lock,Cargo.toml,src/*.rs} > runtime.sha256
cargo nextest --version > a/nextest
rustc -Vv > a/rust
solver/usr/bin/z3 --version > a/solver
cd repo
git switch -qc step/thresholds main
for f in /trial/absent /bin/true; do
    name=${f##*/}
    if /trial/gate plan "$f" > "/trial/a/$name.log" 2>&1; then exit 1; fi
    grep -q 'blocked before edit' "/trial/a/$name.log"
    cp /trial/selected.json "/trial/a/$name.json"
done
/trial/gate plan /trial/solver/usr/bin/z3
for f in absent true; do cmp /trial/selected.json "/trial/a/$f.json"; done
cp /trial/selected.json /trial/a/initial.json
mkdir -p .kiro/specs/thresholds
cp /trial/issued.json .kiro/specs/thresholds/step.json
git add .kiro
git commit -qm 'Require trial effects for both threshold uses'
