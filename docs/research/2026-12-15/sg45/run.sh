#!/usr/bin/env bash
# Use TRIAL after SG44. Each mount contains at most one lifecycle executable.
set -euo pipefail
day=docs/research/2026-12-14
d=${TRIAL:?}
e=$d/results/sg45
mkdir "$e"
expected=fcb8177ee05d9df36107ab60b9ee87a08e1f3f7c4543ac61ced26090dcd29642
policy=250c0b8c6245b2b4186d6ff5f83be3ac914f9bf8b26f61e59fb73445eb530b79
for arm in absent isolated; do
    root=$d/sg45-$arm
    mkdir -p "$root"/{calendar,verifier/target/debug,results}
    tar xf "$day/sg40/receipts.tar.xz" -C "$root/calendar"
    cp "$day/sg41"/{calendar.sh,matrix.py} "$root/"
    cp "$d/results/sg44/archived/reply.json" "$root/"
    if [[ $arm == isolated ]]; then
        tar xf "$day/sg42/receipts.tar.xz" -C "$root/results" sg39
        cp "$d/verifier/target/debug/verify" "$root/verifier/target/debug/lifecycle"
    fi
    TRIAL="$root" bash "$day/sg20/container.sh" bash -ec '
        export CONTRACT=/trial/reply.json CONTRACT_SHA=$1
        bin=verifier/target/debug/lifecycle
        sha256sum calendar.sh matrix.py reply.json calendar/sg39/trials.bundle
        echo "$1  reply.json" | sha256sum -c -
        if [[ $3 == absent ]]; then
            test ! -e "$bin"
            rc=0
            bash calendar.sh > negative.log 2>&1 || rc=$?
            cat negative.log
            test "$rc" = 1
            test "$(grep -c "exit 127" negative.log)" = 3
        else
            sha256sum "$bin" results/sg39/trials.bundle
            echo "$2  $bin" | sha256sum -c -
            python3 -B matrix.py
            bash calendar.sh
            echo "$2  $bin" | sha256sum -c -
        fi' _ "$policy" "$expected" "$arm" > "$e/$arm.log" 2>&1
    tail -5 "$e/$arm.log"
done
sha256sum "$day/sg41"/{calendar.sh,matrix.py} "$day"/sg4{0,2}/receipts.tar.xz docs/research/2026-12-15/sg45/{protocol.md,run.sh} > "$e/harness.sha256"
