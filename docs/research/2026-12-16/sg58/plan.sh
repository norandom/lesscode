#!/usr/bin/env bash
# Run in /trial with clean base and edit trees and two SG57 configurations.
set -euo pipefail
mkdir -p out
date -u +%FT%TZ > out/start
{ core -V; rustc -Vv; cargo nextest --version; git --version; python3 -V; } > out/tools
sha256sum bin/core bin/cargo-nextest protocol.md plan.sh > out/inputs.sha256
for side in base edit; do
    (cd "$side" && find . -type f -print0 | sort -z | xargs -0 sha256sum) > "out/$side.files"
    source=$side
    if [[ $side == edit ]]; then source=step; fi
    sed "s@/trial/check/$source@/trial/$side@" "$source-config.json" > "out/$side.json"
    timeout 600 core step plan --config "out/$side.json" --work "$side-work" \
        --out "out/$side-plan.json" > "out/$side.log" 2>&1
    cp "$side-work/plan-run.json" "out/$side-run.json"
    (cd "$side" && sha256sum --quiet -c "../out/$side.files")
done
date -u +%FT%TZ > out/planned
(cd out && sha256sum * > ../plans.sha256)
