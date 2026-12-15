#!/usr/bin/env bash
set -euo pipefail
cd reply
r=/trial/results
dir=.kiro/specs/replies
ledger=.kiro/steps/ledger.jsonl
test "$(git rev-parse HEAD)" = 0b4af29588fecbe69fb5014fe2e8c9ffc814a653
test ! -e "$ledger"
cp "$r/repair/"{verdict,evidence}.json "$dir/"
for pass in first repeat; do
    timeout 30 core step record --repo /trial/reply --declaration "$dir/step.json"
    test "$(wc -l < "$ledger")" = 1
    cp "$ledger" "$r/$pass.ledger"
done
cmp "$r/first.ledger" "$r/repeat.ledger"
git add "$dir" "$ledger"
git commit -qm 'record ordinary repair'
git diff-tree --no-commit-id --name-only -r HEAD
timeout 30 core step guard --repo /trial/reply --branch step/replies --revision HEAD
git bundle create "$r/record.bundle" step/replies main
git bundle verify "$r/record.bundle"
