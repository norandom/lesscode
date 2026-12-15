#!/usr/bin/env bash
# Inside the container before native record or any evidence commit.
set -euo pipefail
out=/trial/out
active=/trial/live/active.json
plan=/trial/current.json
test ! -e /trial/repo
git clone -q -b step/replies /trial/reply /trial/publication
cd /trial/publication
git config user.name Study
git config user.email study@localhost
git branch main origin/main
dir=.kiro/specs/replies
row=.kiro/steps/ledger.jsonl
test ! -e "$row"
test -z "$(git log --all --oneline -- "$row")"
sha=$(cat "$out/contract.sha256")
echo "$sha  $out/contract.json" | sha256sum -c -
echo "before record $(git rev-parse HEAD) contract $sha"
cp /trial/results/repair/{attempt.json,receipt.json,verdict.json,evidence.json,query.smt2,solver.out} "$dir/"
cp "$plan" "$dir/selected.json"
day=$(date -u +%F)
tomorrow=$(date -u -d "$day +1 day" +%F)
verify() {
    local expected=$1
    shift
    local actual
    actual=$(timeout 30 /trial/verify "$1" "$active" "$plan" "${@:2}")
    echo "$actual $(git rev-parse HEAD)"
    test "$actual" = "$expected"
}
verify appended record "$day"
cp "$row" "$out/precommit.ledger"
verify unchanged record "$tomorrow"
cmp "$row" "$out/precommit.ledger"
git add "$dir" "$row"
git commit -qm 'publish checked reply'
verify accepted guard "$day" HEAD
git bundle create "$out/publication.bundle" --branches
echo "$sha  $out/contract.json" | sha256sum -c -
