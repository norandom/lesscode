#!/usr/bin/env bash
# Full re-execution from the repository root in a fresh TRIAL.
set -euo pipefail
day=docs/research/2026-12-14
s="$day/sg41"
d=${TRIAL:?}
e="$d/results/sg41"
container="$day/sg20/container.sh"
test ! -e "$d-archive"
bash "$day/sg39/setup.sh"
mkdir -p "$d/archived" "$e" "$d/verifier/src/bin" "$d/calendar"
mv "$d/sg38" "$d/archived/"
mkdir "$d/sg38"
cp "$d/archived/sg38"/{current,plan,config,challenges,cli-guard.evidence}.json "$d/sg38/"
cp "$d/archived/sg38/tools.sha256" "$d/sg38/"
mv "$d/archived" "$d-archive"
cp "$d/src"/Cargo.{lock,toml} "$d/verifier/"
cp "$day/sg40/replay.rs" "$d/verifier/src/main.rs"
cp "$day"/sg39/{bind,check,challenge,lifecycle,replay}.py "$day"/sg40/*.py "$d/"
patch -d "$d" -p1 < "$day/sg40/sg39.patch"
cp "$s"/{calendar.sh,matrix.py} "$d/"
cp "$s/lifecycle.rs" "$d/verifier/src/bin/"
patch -R -d "$d/verifier/src/bin" -p1 < "$s/calendar.patch"
bash "$container" cargo build --locked --offline --manifest-path verifier/Cargo.toml > "$e/build.log" 2>&1
tar xf "$day/sg40/receipts.tar.xz" -C "$d/calendar"
tar xf "$day/sg40/receipts.tar.xz" -C "$d/results"
bash "$container" python3 -B matrix.py > "$e/matrix.log"
mv "$d/matrix" "$d/matrix-initial"
mv "$d/results/sg39" "$d/results/sg39-original"
mkdir "$d/results/sg39"
status=0
bash "$container" bash calendar.sh > "$e/calendar-first.log" || status=$?
test "$status" = 1
test "$(grep -c 'refused ledger content' "$e/calendar-first.log")" = 3
bash "$s/live.sh" > "$e/live.log" 2>&1
bash "$s/correct.sh"
