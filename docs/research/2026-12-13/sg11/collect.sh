# Collect compact receipts and queries from a completed replay.
set -eu
cd "${TRIAL:?set TRIAL to the replay directory}"
mkdir evidence
for arm in rounding repair; do
    cp "$arm/verdict.json" "evidence/$arm-verdict.json"
    cp "$arm/evidence.json" "evidence/$arm-criterion.json"
    grep -E '^(witness|length|full differences)' "$arm/criterion.log" >"evidence/$arm.txt"
    for n in 0 1 2 3 4 5; do
        dir="$arm/run$n"
        sha256sum "$arm/n$n.json" "$dir/census.smt2" "$dir/census.txt" "$dir/all-base.json" "$dir/all-edit.json" >> evidence/outputs.sha256
        cat "$dir/result.json" >>"evidence/$arm-receipts.txt"
        printf '\n' >>"evidence/$arm-receipts.txt"
    done
done
for n in 2 3 4; do
    for part in inputs base edit; do
        cp "rounding/run$n/witness-base-edit-$part.json" "evidence/witness-$n-$part.json"
    done
    cp "rounding/run$n/witness-base-edit.smt2" "evidence/witness-$n.smt2"
done
cp controls.log evidence/
