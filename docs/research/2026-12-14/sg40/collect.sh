#!/usr/bin/env bash
set -euo pipefail
day=docs/research/2026-12-14
s="$day/sg40"
d=${TRIAL:?}
r="$d/results/sg39"
git -C "$d/history" bundle create "$r/trials.bundle" --branches='trials/*'
git -C "$d/history" bundle verify "$r/trials.bundle"
cp "$d"/sg38/{plan,config,challenges}.json "$r/"
for attempt in first selected retry; do
    cp "$d/check-$attempt/"*.json "$r/$attempt/"
done
sha256sum "$s"/*.{py,sh,rs,patch,md} "$day"/sg39/*.{py,sh} "$day"/sg38/{lower,criterion}.py > "$r/harness.sha256"
(cd "$d" && sha256sum bind.py challenge.py check.py lifecycle.py validate.py probes.py verifier/src/main.rs verifier/Cargo.{lock,toml} verifier/target/debug/lesscode-core rebuilt/{base,step}/target/debug/lesscode-model) > "$r/runtime.sha256"
measure() {
    local language=$1 base=$2 output=$3
    shift 3
    local args=()
    printf '%s\n' "$@" > "$r/$output.files"
    for path in "$@"; do args+=(--file "$path"); done
    (cd "$base" && lesscode-core deconvolute measure-scope --lang "$language" --root . "${args[@]}") > "$r/$output.metrics"
}
mapfile -t rust < <(python3 -c 'import json,sys; print(*json.load(open(sys.argv[1]))["files"],sep="\n")' "$r/config.json")
for arm in base step; do measure rust "$d/rebuilt/$arm" "$arm" "${rust[@]}"; done
cp "$day/sg39/audit.py" "$d/audit39.py"
measure python "$d" research bind.py check.py challenge.py lifecycle.py replay.py validate.py probes.py lower.py criterion.py audit.py audit39.py
measure rust . cli native/src/main.rs native/src/step/*.rs
measure rust . verifier "$s/replay.rs"
python3 "$day/sg39/audit.py" "$r"
(cd "$r" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS)
tar -C "$d/results" -cJf "$d/receipts.tar.xz" sg39
