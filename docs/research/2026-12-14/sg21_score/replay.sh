#!/bin/bash
# At the repository root, run after generation has exited and sealed the stream.
set -euo pipefail

trial=$(realpath "${TRIAL:?set TRIAL to the prepared trial directory}")
base=48010b5e2b63650c969a17849043e4b5af31e517
day=docs/research/2026-12-14
sg20="$day/sg20"
result="$trial/results"
provenance="$result/held-out-replay.log"

sealed=$(cat "$result/stream.sha256")
function verify_seal {
    [[ $(cat "$result/stream.sha256") == "$sealed" ]]
    printf '%s  %s\n' "$sealed" "$result/streams.jsonl" | sha256sum --check
}
verify_seal

expected=$(mktemp -d "$trial/score-source-check.XXXXXX")
trap 'rm -rf -- "$expected"' EXIT
{
    date -u -Is
    printf 'source %s\nstream %s\n' "$base" "$sealed"
    sha256sum --check "$day/sg21_score/pins.sha256"
    (cd "$trial" && sha256sum --check "$OLDPWD/$sg20/pins.sha256")
    git archive "$base" native model tools/guide-optimizer | tar xf - -C "$expected"
    python3 "$sg20/prepare.py" "$expected" docs/experiments/state-consolidation/reply-machine/harness.rs /dev/null
    diff -qr --exclude=target "$expected" "$trial/src"
    mkdir -p "$trial/scorer"
    cp "$sg20"/{score.py,variants.py} "$trial/scorer/"
    TRIAL="$trial" SG20_NET=none bash "$sg20/container.sh" python3 scorer/score.py
    diff -qr --exclude=target "$expected" "$trial/src"
    verify_seal
    (cd "$result" && sha256sum offline.json examples.json replay-*.log)
    date -u -Is
} 2>&1 | tee "$provenance"
