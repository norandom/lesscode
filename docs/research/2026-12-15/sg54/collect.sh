#!/usr/bin/env bash
# Add the build receipts to SG51's native logs and measure the assembled engine.
set -euo pipefail
s=docs/research/2026-12-15
d=${TRIAL:?}
w=$d/sg46
for artifact in sg52/before.py sg52/publish.sh sg53/inject.py sg54/substitute.py; do
    cmp "$w/${artifact#*/}" "$s/$artifact"
done
cmp "$w/clean.smt2" "$w/live/3/1.smt2"
cp "$w/clean.smt2" "$w/out/substitution.smt2"
git -C "$w/publication" bundle verify "$w/out/publication.bundle" > "$w/out/publication-bundle.log" 2>&1
sed -e 's/{capture,exercise,challenge,check/{substitute,inject,before,capture,exercise,challenge,check/' \
    -e 's|^sha256sum "$s"/sg51/|sha256sum "$s"/sg54/*.{rs,py,sh,md} "$s"/sg{52,53}/*.{rs,py,sh,md,xz} "$s"/sg51/receipts.tar.xz "$s"/sg51/|' \
    -e 's/bind.rs live.rs discover.rs/bind.rs live.rs observers.rs completion.rs relation.rs discover.rs/' "$s/sg51/collect.sh" | bash
