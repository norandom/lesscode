#!/usr/bin/env bash
set -euo pipefail
cp changed.request results/negative.request
cp changed.plan results/negative.plan
cp changed.verdict results/negative.verdict
sed -i 's/"result":"refused"/"result":"accepted"/' changed.verdict
replace_pin() {
    local old new
    old=$(sha256sum "$1" | cut -d' ' -f1)
    new=$(sha256sum "$2" | cut -d' ' -f1)
    sed -i "s/$old/$new/g" "$3"
}
replace_pin results/negative.verdict changed.verdict changed.plan
replace_pin results/negative.plan changed.plan changed.request
cp changed.request request.json
rc=0
timeout 180 ./invoke results/positive > results/positive.log 2>&1 || rc=$?
echo "changed positive exit $rc"
test "$rc" = 1
cp selection.json results/positive/selection
cmp selection.json results/positive/start.json
test ! -e results/positive/bundle
grep -F '"result":"accepted"' results/positive/raw/verdict.json
grep -Fx 'refused JVM difference' results/positive.log
for f in differences raw/{base.tsv,step.tsv,base.out,step.out,difference.out}; do
    cmp "results/fault/$f" "results/positive/$f"
done
