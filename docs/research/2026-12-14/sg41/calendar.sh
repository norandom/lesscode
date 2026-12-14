#!/usr/bin/env bash
# Run in the SG20 container against the original SG40 clean case.
set -euo pipefail
cd /trial
src=/trial/calendar/sg39
git clone -q -b trials/control "$src/trials.bundle" calendar/case
cd calendar/case
git branch main "$(python3 -c 'import json; print(json.load(open("../../calendar/sg39/selected/end.json"))["base"])')"
commit=$(git rev-parse HEAD)
git switch -q --detach HEAD^
git restore --source="$commit" -- .kiro/specs/replies/ .kiro/steps/
ledger=.kiro/steps/ledger.jsonl
judge() {
    local expected=$1 status=$2 action=$3 rc=0 output
    shift 3
    output=$(timeout 30 /trial/verifier/target/debug/lifecycle "$action" "$src/selected/end.json" "$src/plan.json" 2026-12-15 "$@") || rc=$?
    echo "$action day 2026-12-15 exit $rc $output"
    if [[ "$output" != "$expected" || "$rc" != "$status" ]]; then mismatch=1; fi
}
mismatch=0
judge unchanged 0 record
judge accepted 0 guard "$commit"
cmp "$ledger" "$src/control.ledger"
sed -i 's/2026-12-14/2026-02-29/' "$ledger"
cp "$ledger" ../invalid
judge "refused ledger format" 1 record
cmp "$ledger" ../invalid
exit "$mismatch"
