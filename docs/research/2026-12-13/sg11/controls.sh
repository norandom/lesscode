set -eu
cd /trial
# Re-run each original witness through the rebuilt baseline and repaired edit.
for n in 2 3 4; do
    witness="rounding/run$n/witness-base-edit"
    for arm in base edit; do
        "repair/$arm/run" "$witness-inputs.json" "regression-$n-$arm.json"
        cmp "$witness-base.json" "regression-$n-$arm.json"
    done
    if cmp -s "$witness-base.json" "$witness-edit.json"; then exit 1; fi
    echo "length $n witness repaired"
done
mkdir wrong stale missing
for dir in wrong stale missing; do
    ln -s /trial/repair/base "$dir/base"
    ln -s /trial/repair/edit "$dir/edit"
done
cp -r rounding/run0 stale/
reject() {
    label=$1
    pattern=$2
    if (cd "$label" && /trial/target/debug/sg6-lower) >"$label.log" 2>&1; then
        exit 1
    fi
    grep -F "$pattern" "$label.log"
}
SG_WRONG=1 reject wrong 'model mismatch'
reject stale 'stale output'
mv z3/usr/bin/z3 z3/usr/bin/saved
trap 'mv z3/usr/bin/saved z3/usr/bin/z3' EXIT
reject missing 'No such file or directory'
