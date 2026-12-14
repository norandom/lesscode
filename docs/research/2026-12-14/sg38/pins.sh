#!/usr/bin/env bash
set -euo pipefail
out=/trial/results/pins
mkdir "$out"
cd /trial/specimen
cp /trial/pin.rs tests/captured.rs
for arm in original clean clear-findings omit-key; do
    rev=main
    if [[ $arm != original ]]; then
        rev=$(python3 -c 'import json,sys; print(json.load(open("/trial/results/sg37/"+sys.argv[1]+"/receipt.json"))["revision"])' "$arm")
    fi
    git show "$rev:src/stream_monitor.rs" > src/stream_monitor.rs
    status=0
    cargo nextest run --offline --locked --test captured > "$out/$arm.log" 2>&1 || status=$?
    if [[ $arm == original || $arm == clean ]]; then
        test "$status" = 0
    else
        test "$status" = 100
        grep -q '1 failed' "$out/$arm.log"
    fi
done
