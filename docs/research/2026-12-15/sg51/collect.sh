#!/usr/bin/env bash
set -euo pipefail
d=${TRIAL:?}
root=$(dirname "$d")
w=$d/sg46
e=$w/out
s=docs/research/2026-12-15
old=docs/research/2026-12-14
sha256sum --quiet -c "$root/freeze.sha256"
(cd "$w" && sha256sum --quiet -c results/runtime.sha256 && sha256sum --quiet -c adapter.sha256)
cp "$root"/{freeze.sha256,start,setup.log} "$e/"
cp "$w"/{controls.sh,native.sh,check.py,tools.sha256,plan-work/plan-run.json} "$w/results/"
find "$w/check-retry" -maxdepth 1 -name '*.json' -exec cp -t "$w/results/retry/" {} +
cp "$d/oracle/plan.json" "$e/reference-plan.json"
cp "$d/oracle/step.json" "$e/reference-declaration.json"
cp "$w"/{current.json,main.bundle} "$e/"
cp -r "$d/verifier/src/bin" "$e/engine"
cp "$d"/verifier/Cargo.{lock,toml} "$e/engine/"
mkdir -p "$e/harness"
cp "$w"/{capture,exercise,challenge,check,replay,probe,criterion,lower}.py "$e/harness/"
cp "$s"/sg{49/compare,51/audit}.py "$e/harness/"
sha256sum "$s"/sg51/*.{rs,py,sh,md} "$s"/sg50/{build.sh,sg44.patch,capture.py,exercise.py,native.rs,receipts.tar.xz} \
    "$s"/sg49/*.{rs,py,sh,sha256,xz} "$s"/sg47/{setup.sh,build.sh,controls.sh,probes.sh,schedule.rs,reply.json} \
    "$s"/sg46/{setup.sh,discover.rs,check.py} "$s/sg44/verify.rs" "$old"/{sg41/lifecycle.rs,sg38/criterion.py,sg38/lower.py,sg38/receipts.tar.xz,sg22/Cargo.lock.example,sg22/replay.sh,sg20/container.sh} \
    "$old"/{sg39,sg38,sg28}/setup.sh > "$e/harness.sha256"
lesscode-core --version > "$e/version"
sha256sum "$(command -v lesscode-core)" >> "$e/version"
measure() {
    local group=$1 lang=$2
    shift 2
    local files=()
    printf '%s\n' "$@" > "$e/$group.scope"
    for path in "$@"; do files+=(--file "$path"); done
    lesscode-core deconvolute measure-scope --lang "$lang" --root . "${files[@]}" > "$e/$group.metrics"
}
(cd "$e/engine" && measure engine rust bind.rs live.rs discover.rs schedule.rs verify/*.rs)
(cd "$e/harness" && measure harness python *.py)
measure lifecycle rust native/src/main.rs native/src/step/{mod,check,check_runs,context,declaration,guard,ledger,record,revisions,trees,verdict}.rs native/tests/step_{check,guard}.rs
for arm in missed pinned repair; do
    src="$w/check-$arm"
    cp "$src"/*.json "$w/results/$arm/"
    for side in base step; do
        run=$src/$side-run
        if test -d "$run"; then
            logs="$w/results/$arm/$side-run"
            mkdir -p "$logs"
            find "$run" -maxdepth 1 -type f -name '*.log' -exec cp -t "$logs" {} +
        fi
        (cd "$src/$side" && measure "$arm-$side" rust src/{error,lib,main,request,repair}.rs tests/repair.rs)
    done
done
git -C "$w/repo" bundle verify "$e/cases.bundle" > "$e/cases.log" 2>&1
git -C "$w/repo" bundle verify "$w/results/history.bundle" > "$e/history.log" 2>&1
git -C "$w/repo" diff --exit-code changed-query direct-query
git -C "$w/reply" bundle create "$e/inputs.bundle" --branches
cmp "$e/first.ledger" "$w/results/first.ledger"
cmp "$e/repeat.ledger" "$e/first.ledger"
cmp "$w/live/active.json" "$w/live/4/start.json"
(cd "$w" && find live out results -type f -print0 | sort -z | xargs -0 sha256sum > SUMS && sha256sum --quiet -c SUMS)
tar -C "$w" -cJf "$root/receipts.tar.xz" SUMS live out results
sha256sum "$root/receipts.tar.xz"
