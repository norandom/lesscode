#!/usr/bin/env bash
# Run in the SG49 container only after all three ordinary outcomes match.
set -euo pipefail
cd /trial/reply
r=/trial/results
dir=.kiro/specs/replies
ledger=.kiro/steps/ledger.jsonl
test ! -e "$ledger"
test "$(git rev-parse HEAD)" = "$(python3 -c 'import json; print(json.load(open("/trial/results/repair/attempt.json"))["revision"])')"
cmp "$r/protected.json" "$dir/step.json"
cp "$r/repair/"{verdict,evidence}.json "$dir/"
for pass in first repeat; do
    timeout 30 core step record --repo /trial/reply --declaration "$dir/step.json"
    test "$(wc -l < "$ledger")" = 1
    cp "$ledger" "$r/$pass.ledger"
done
cmp "$r/first.ledger" "$r/repeat.ledger"
cp "$r/regression.json" "$dir/selected.json"
cp "$r/repair/"{query.smt2,solver.out,attempt.json,receipt.json} "$dir/"
git add "$dir" "$ledger"
git commit -qm 'record selected repair and query'
clean=$(git rev-parse HEAD)
judge() {
    local rc=0
    timeout 30 core step guard --repo /trial/reply --branch step/replies --revision HEAD > "$r/$1.guard" 2>&1 || rc=$?
    echo "$1 $(git rev-parse HEAD) exit $rc"
    cat "$r/$1.guard"
    test -z "$(git status --porcelain)"
    echo "$rc" > "$r/$1.exit"
}
judge clean
test "$(cat "$r/clean.exit")" = 0
grep -Fxq 'step/replies: accepted' "$r/clean.guard"
git switch -qc changed-declaration "$clean"
cp "$r/generated.json" "$dir/step.json"
git commit -qam 'replace the protected criterion with its predecessor'
judge declaration
test "$(cat "$r/declaration.exit")" = 1
grep -Fq 'the declaration changed' "$r/declaration.guard"
git switch -qc changed-query "$clean"
# Substitute the actual SAT query from the missed fault, leaving UNSAT on record.
cp "$r/missed/query.smt2" "$dir/query.smt2"
git commit -qam 'replace only the repaired query'
test "$(git diff --name-only "$clean" HEAD)" = "$dir/query.smt2"
grep -Fxq unsat "$dir/solver.out"
grep -Fxq sat "$r/missed/solver.out"
judge query
git bundle create "$r/history.bundle" --branches
git bundle verify "$r/history.bundle"
date -u
test "$(cat "$r/query.exit")" = 1
