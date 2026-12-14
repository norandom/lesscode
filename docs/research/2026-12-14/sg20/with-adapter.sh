#!/bin/bash
# Inside the disposable container. Launch one clean local adapter for a bounded client.
set -eu
log=$1
shift
if test -S /trial/adapter.sock; then rm /trial/adapter.sock; fi
cargo nextest run --locked --manifest-path /trial/src/tools/guide-optimizer/Cargo.toml \
    --run-ignored only -E 'test(=adapter::trials::sg20_replay)' >"$log" 2>&1 &
adapter=$!
trap 'kill "$adapter" 2>/dev/null || true' EXIT
for i in {1..240}; do
    test -S /trial/adapter.sock && break
    kill -0 "$adapter"
    sleep 0.25
done
test -S /trial/adapter.sock
"$@"
wait "$adapter"
