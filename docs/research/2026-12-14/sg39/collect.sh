#!/usr/bin/env bash
set -euo pipefail
day=docs/research/2026-12-14
s="$day/sg39"
r="$TRIAL/results/sg39"
git -C "$TRIAL/history" bundle create "$r/trials.bundle" --branches='trials/*'
git -C "$TRIAL/history" bundle verify "$r/trials.bundle"
cp "$TRIAL"/sg38/{plan,config,challenges}.json "$r/"
for attempt in first selected retry; do
    cp "$TRIAL/check-$attempt/"*.json "$r/$attempt/"
done
sha256sum "$s"/*.py "$s"/*.sh "$s/protocol.md" "$day"/sg38/{lower,criterion}.py > "$r/harness.sha256"
measure() {
    local language=$1 base=$2 output=$3
    shift 3
    local args=()
    printf '%s\n' "$@" > "$r/$output.files"
    for path in "$@"; do args+=(--file "$path"); done
    (cd "$base" && lesscode-core deconvolute measure-scope --lang "$language" --root . "${args[@]}") > "$r/$output.metrics"
}
mapfile -t rust < <(python3 -c 'import json,sys; print(*json.load(open(sys.argv[1]))["files"],sep="\n")' "$r/config.json")
measure rust "$TRIAL/reply" reply "${rust[@]}"
cmp "$r/reply.metrics" "$TRIAL/sg38/repair-metrics.log"
measure python . research "$s"/*.py "$day"/sg38/{lower,criterion}.py
measure rust . cli native/src/main.rs native/src/step/*.rs
python3 "$s/audit.py" "$r"
(cd "$r" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS)
tar -C "$TRIAL/results" -cJf "$TRIAL/receipts.tar.xz" sg39
