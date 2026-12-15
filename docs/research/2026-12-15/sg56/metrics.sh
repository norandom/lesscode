#!/usr/bin/env bash
# Host measurement of the product responsibility, isolated trial and research support.
set -euo pipefail
x=${1:?}
g=docs/research/2026-12-15/sg56
measure_group() {
    local out=$1 lang=$2
    shift 2
    local files=()
    printf '%s\n' "$@" > "$x/metrics/$out.scope"
    for path in "$@"; do files+=(--file "$path"); done
    lesscode-core deconvolute measure-scope --lang "$lang" --root . "${files[@]}" > "$x/metrics/$out.json"
}
if [[ "$2" == research ]]; then
    measure_group interpreter rust "$g"/{main,domain,lower,compare}.rs
    measure_group support python "$g"/*.py
    measure_group checks rust native/src/main.rs native/src/step/{mod,check,check_runs,context,declaration,guard,ledger,record,revisions,trees,verdict}.rs native/tests/step_{check,guard}.rs
    exit
fi
cd "$x/full"
measure_group "$2-production" rust model/src/*.rs
measure_group "$2-calls" rust model/src/*.rs model/tests/{measure,guard,guard_command}.rs model/tests/{binary,stub_endpoint}/*.rs
cd "$x/work/repo"
measure_group "$2-isolated" rust src/*.rs tests/measure.rs
