#!/usr/bin/env bash
# From the project root. Use a fresh TRIAL under ~/.cache/lesscode.
set -euo pipefail
d=${TRIAL:?}
old=docs/research/2026-12-14
day=docs/research/2026-12-15
s=$day/sg50
mkdir -p "$d"
mkdir "$d/out" "$d/cargo" "$d/verifier"
date -u +%FT%TZ > "$d/out/start"
sha256sum "$s/protocol.md" > "$d/out/freeze.sha256"
echo "0e1004e3641dc00ed4a9c6af5947bef16c931b314f5f053d37dcb195a6e486b0  $day/sg49/receipts.tar.xz" | sha256sum -c -
tar xf "$day/sg49/receipts.tar.xz" -C "$d"
(cd "$d/results" && sha256sum --quiet -c SUMS)
git clone -q -b step/replies "$d/results/history.bundle" "$d/repo"
git -C "$d/repo" bundle verify "$d/results/history.bundle" > "$d/out/bundle.log" 2>&1
git -C "$d/repo" branch main origin/main
cp "$old/sg22/Cargo.lock.example" "$d/verifier/Cargo.lock"
sed -n '/^\[package\]/,/^TOML$/{ /^TOML$/!p; }' "$old/sg22/replay.sh" > "$d/verifier/Cargo.toml"
mkdir -p "$d/verifier/src/bin/verify"
# Use the local registry when it contains all pinned crates.
registry=index.crates.io-1949cf8c6b5b557f
local=${CARGO_HOME:-$HOME/.cargo}/registry
cache=$d/cargo/registry
mkdir -p "$cache"/{cache,index}/"$registry"
cp -r "$local/index/$registry"/{.cache,config.json} "$cache/index/$registry/"
awk -F '"' '/^name = / {n=$2} /^version = "/ && n!="lesscode-core" {print n "-" $2 ".crate"}' "$d/verifier/Cargo.lock" |
while read -r crate; do
    cp "$local/cache/$registry/$crate" "$cache/cache/$registry/"
done
