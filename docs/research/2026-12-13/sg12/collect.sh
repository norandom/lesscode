set -eu
cd /trial
mkdir evidence
cp plan.json saved-ledger controls.log steps.log recheck.log evidence/
cp src/.kiro/specs/trial/step.json evidence/
grep -E 'PASS |Summary ' tests.log >evidence/regressions.txt
head -1 wrong.log >evidence/wrong.txt
for arm in rounding repair; do
    cp "$arm/verdict.json" "evidence/$arm-verdict.json"
    for n in 0 1 2 3 4 5; do
        dir="$arm/proof/run$n"
        cat "$dir/result.json" >>"evidence/$arm-receipts.txt"
        printf '\n' >>"evidence/$arm-receipts.txt"
        sha256sum "$arm/proof/n$n.json" "$dir/result.json" "$dir/compare-base-edit.smt2" \
          "$dir/compare-base-edit.txt" "$dir/census.smt2" "$dir/census.txt" \
          "$dir/all-base.json" "$dir/all-edit.json" >>evidence/outputs.sha256
    done
done
for n in 2 3 4; do
    cp "rounding/proof/run$n/witness-base-edit-inputs.json" "evidence/witness-$n.json"
done
sha256sum -c evidence/outputs.sha256 --quiet
