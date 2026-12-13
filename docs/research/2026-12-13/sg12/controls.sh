set -eu
cd /trial
for n in 2 3 4; do
    witness="rounding/proof/run$n/witness-base-edit"
    for arm in base edit; do
        "repair/proof/$arm/run" "$witness-inputs.json" "regression-$n-$arm.json"
        cmp "$witness-base.json" "regression-$n-$arm.json"
    done
    echo "length $n witness repaired"
done
mkdir wrong
ln -s /trial/repair/proof/base /trial/repair/proof/edit wrong/
if (cd wrong && SG_WRONG=1 /trial/target/debug/sg6-lower) >wrong.log 2>&1; then exit 1; fi
grep -F 'model mismatch base row 0' wrong.log
test ! -f wrong/run0/result.json
cd src
spec=.kiro/specs/trial
ledger=.kiro/steps/ledger.jsonl
proof=/trial/repair/proof
record() { core step record --declaration "$spec/step.json"; }
guard() { core step guard --branch step/trial; }
refuse() {
    status=0
    "$@" || status=$?
    test "$status" = 1
}
both() {
    echo "$1"
    refuse record
    refuse guard
    if test -f /trial/saved-ledger; then cmp /trial/saved-ledger "$ledger"; else test ! -f "$ledger"; fi
}
# These alterations are confined to the disposable test repository.
receipt=$proof/run2/result.json
mv "$receipt" /trial/saved-receipt
both 'missing solver receipt'
cp /trial/rounding/proof/run2/result.json "$receipt"
both 'receipt from refused edit'
mv /trial/saved-receipt "$receipt"
cp "$spec/verdict.json" /trial/saved-verdict
sed -i 's/"smt":/"removed":/' "$spec/verdict.json"
both 'removed binding'
cp /trial/saved-verdict "$spec/verdict.json"
mv /trial/plan.json /trial/saved-plan
sed 's/"required": true/"required": false/' /trial/saved-plan >/trial/plan.json
both 'disabled plan obligation'
mv /trial/saved-plan /trial/plan.json
record
guard
cp "$ledger" /trial/saved-ledger
grep -q '"smt"' "$ledger"
printf ' ' >>"$receipt"
both 'receipt bytes changed after record'
truncate -s -1 "$receipt"
printf ' ' >>"$spec/verdict.json"
both 'verdict bytes changed after record'
cp /trial/saved-verdict "$spec/verdict.json"
record
cmp /trial/saved-ledger "$ledger"
guard
git commit --allow-empty -qm 'advance revision without touching sources'
both 'stale revision with unchanged scope'
