#!/usr/bin/env bash
# Run from the repository root with TRIAL set to a new absolute scratch path.
set -euo pipefail
day=docs/research/2026-12-14
s="$day/sg40"
d=${TRIAL:?}
r="$d/results/sg39"  # preserve the SG39 harness layout inside this experiment
container="$day/sg20/container.sh"
test ! -e "$d-archive"
bash "$day/sg39/setup.sh"
mkdir -p "$d/archived" "$r" "$d/verifier/src"
mv "$d/sg38" "$d/archived/"
mkdir "$d/sg38"
cp "$d/archived/sg38"/{current,plan,config,challenges,cli-guard.evidence}.json "$d/sg38/"
cp "$d/archived/sg38/tools.sha256" "$d/sg38/"
mv "$d/archived" "$d-archive"
cp "$d/src"/Cargo.{lock,toml} "$d/verifier/"
cp "$s/replay.rs" "$d/verifier/src/main.rs"
cp "$day"/sg39/{bind,check,challenge,lifecycle,replay}.py "$s"/*.py "$d/"
patch -d "$d" -p1 < "$s/sg39.patch"
bash "$container" cargo build --locked --offline --manifest-path verifier/Cargo.toml > "$r/build.log" 2>&1
bash "$container" python3 -B check.py pair > "$r/pair.log" 2>&1
bash "$s/finish.sh"
