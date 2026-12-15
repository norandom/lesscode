#!/usr/bin/env bash
# From the project root. Supply a new absolute scratch root under ~/.cache/lesscode.
set -euo pipefail
s=docs/research/2026-12-15
root=${TRIAL:?}
mkdir "$root"
date -u +%FT%TZ > "$root/start"
sha256sum "$s/sg51/protocol.md" > "$root/freeze.sha256"
export TRIAL=$root/run
w=$TRIAL/sg46
timeout 900 bash "$s/sg49/setup.sh" > "$root/setup.log" 2>&1
timeout 900 bash "$s/sg51/build.sh"
bash "$s/sg49/prepare.sh"
bash "$s/sg49/replay.sh"
timeout 900 bash "$s/sg51/verifier.sh"
mkdir "$TRIAL/old"
echo "0e1004e3641dc00ed4a9c6af5947bef16c931b314f5f053d37dcb195a6e486b0  $s/sg49/receipts.tar.xz" | sha256sum -c -
tar xf "$s/sg49/receipts.tar.xz" -C "$TRIAL/old"
(cd "$TRIAL/old/results" && sha256sum --quiet -c SUMS)
python3 -B "$s/sg51/audit.py" "$TRIAL" | tee "$w/out/audit.log"
bash "$s/sg51/native.sh"
bash "$s/sg51/run.sh"
bash "$s/sg51/collect.sh"
