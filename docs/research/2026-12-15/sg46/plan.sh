#!/usr/bin/env bash
set -euo pipefail
export CARGO_NET_OFFLINE=true
r=/trial/results
cd reply
refuse() {
    local rc=0
    timeout 30 discover "$2" > "$r/$1.stdout" 2> "$r/$1.stderr" || rc=$?
    test "$rc" = 1 && test ! -s "$r/$1.stdout" && grep -Fx "Error: \"$3\"" "$r/$1.stderr" || exit 1
}
refuse missing absent_function 'seed count'
git switch -qc controls
echo '// changed' >> src/lib.rs
refuse dirty with_repairs 'dirty checkout'
git restore src/lib.rs
echo 'pub fn with_repairs() {}' >> src/request.rs
git commit -qam 'duplicate seed'
refuse ambiguous with_repairs 'seed count'
git switch -q main
git switch -qc tests
git mv tests/repair.rs tests/renamed.rs
git commit -qm 'renamed integration target'
discover with_repairs > "$r/renamed.json"
cp tests/renamed.rs tests/second.rs
git add tests/second.rs
git commit -qm 'second test'
refuse multiple with_repairs 'integration target count'
git switch -q main
git rev-parse HEAD > "$r/base"
discover with_repairs > "$r/config.json"
python3 - <<'PY'
import json
before=json.load(open("../config.json"))
after=json.load(open("../results/config.json"))
renamed=json.load(open("../results/renamed.json"))
assert renamed["test"][-1]=="renamed"
renamed["test"][-1]="repair"
assert renamed==after
for item in before,after:
    item["files"].sort()
assert before==after
PY
core deconvolute measure-scope --lang rust --root . --file src/error.rs --file src/lib.rs --file src/main.rs --file src/repair.rs --file src/request.rs --file tests/repair.rs > "$r/scope.metrics"
date -Is
timeout 900 core step plan --config "$r/config.json" --work /trial/plan-work --out "$r/plan.json" > "$r/plan.log" 2>&1
date -Is
