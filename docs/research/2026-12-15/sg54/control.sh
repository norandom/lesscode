#!/usr/bin/env bash
# Build the independent R286 repair outside the check mount.
set -euo pipefail
s=docs/research/2026-12-15
d=${TRIAL:?}
w=$d/sg46
echo "f0598289eaa2827ae08084802d867c122a7fa6f93cb0638d7116a4545cbb6bae  $s/sg53/receipts.tar.xz" | sha256sum -c -
mkdir "$d/prior"
tar xf "$s/sg53/receipts.tar.xz" -C "$d/prior"
(cd "$d/prior" && sha256sum --quiet -c SUMS)
git -c init.defaultBranch=main clone -q --mirror "$d/prior/out/inputs.bundle" "$d/oracle.git"
mkdir -p "$d/proofs/3/step"
git -C "$d/oracle.git" archive 2d1cdb5 Cargo.toml Cargo.lock src | tar xf - -C "$d/proofs/3/step"
bash docs/research/2026-12-14/sg20/container.sh bash -ec 'cd proofs/3/step; cargo build --locked --offline --target-dir /trial/criterion-build/step' > "$w/results/oracle.log" 2>&1
cp "$d/criterion-build/step/debug/lesscode-model" "$w/clean.exe"
(cd "$w" && sha256sum clean.exe > results/clean.sha256)
