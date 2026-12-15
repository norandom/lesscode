#!/usr/bin/env bash
set -euo pipefail
d=${TRIAL:?}
old=docs/research/2026-12-14
day=docs/research/2026-12-15
s=$day/sg50
v=$d/verifier/src/bin/verify
sed -n '2,11p; /^fn \(require\|git\|revision\|digest\|regular\|line\|entry\|civil_date\|tree\|main\)(/,/^}/p' "$old/sg41/lifecycle.rs" > "$v/shared.rs"
cp "$s/native.rs" "$v/"
cp "$day/sg44/verify.rs" "$v/main.rs"
patch -d "$v" -p1 < "$s/sg44.patch"
bash "$old/sg20/container.sh" cargo build --locked --offline --manifest-path verifier/Cargo.toml --bin verify -j1 > "$d/out/build.log" 2>&1
(cd "$d" && sha256sum verifier/{Cargo.lock,Cargo.toml,src/bin/verify/*.rs,target/debug/verify} > out/runtime.sha256)
