#!/usr/bin/env bash
set -euo pipefail
s=docs/research/2026-12-14/sg38
r="$TRIAL/results/sg38"
mkdir -p "$r/stream" "$r/runs"
cp -r "$STREAM_TRIAL/results/"{sg37,pins} "$r/stream/"
cp "$TRIAL"/{start,direct,cli,protect,challenge,replay,stream}.log "$r/"
cp "$TRIAL"/{config,variants}.json "$r/"
cp "$TRIAL/plan-work/plan-run.json" "$r/runs/"
for path in "$TRIAL"/check-*; do
    dest="$r/runs/$(basename "$path")"
    mkdir -p "$dest"
    find "$path" -maxdepth 1 -name '*.json' -exec cp {} "$dest/" \;
    (cd "$path" && find . -name 'first-run-*.log' -exec cp --parents {} "$dest/" \;)
done
if test -d "$TRIAL/results/initial"; then
    cp -r "$TRIAL/results/initial" "$r/"
fi
sha256sum "$s"/*.py "$s"/*.rs "$s"/*.sh "$s/protocol.md" > "$r/harness.sha256"
(cd "$TRIAL" && sha256sum bin/* solver/usr/bin/z3 parser.zip rust.zip > "$r/tools.sha256")
(cd "$r" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS)
