#!/usr/bin/env bash
set -euo pipefail
day=docs/research/2026-12-14
s="$day/sg42"
d=${TRIAL:?}
mkdir -p "$d/verifier/src/bin" "$d/results/sg39" "$d/results/sg42" "$d/calendar"
test ! -e "$d-archive"
mv "$d/sg38" "$d-archive"
mkdir "$d/sg38"
cp "$d-archive"/{current,plan,config,challenges,cli-guard.evidence}.json "$d/sg38/"
cp "$d-archive/tools.sha256" "$d/sg38/"
cp "$d/src"/Cargo.{lock,toml} "$d/verifier/"
cp "$day/sg40/replay.rs" "$d/verifier/src/main.rs"
cp "$day/sg41/lifecycle.rs" "$s/invoke.rs" "$d/verifier/src/bin/"
cp "$day"/sg39/{bind,check,challenge,replay}.py "$day"/sg40/*.py "$day"/sg41/{matrix.py,calendar.sh} "$d/"
patch -d "$d" -p1 < "$day/sg40/sg39.patch"
cp "$day/sg41/bridge.py" "$d/lifecycle.py"
# Keep the fixture utilities and collector only. There is no Python publication path.
sed -i '/^def select(/,/^def check_inputs(/{ /^def check_inputs(/!d; }; /^def manifest(/,$d' "$d/bind.py"
sed -i 's/begin, //;s/seal, spec/spec/; /^def run(/,$d' "$d/check.py"
tar xf "$day/sg40/receipts.tar.xz" -C "$d/calendar"
bash "$day/sg20/container.sh" cargo build --locked --offline --manifest-path verifier/Cargo.toml > "$d/results/sg42/build.log" 2>&1
