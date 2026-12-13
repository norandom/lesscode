# Recheck the plan with the revised preflight and the original baseline.
set -eu
cd /trial
git clone --quiet --local --branch main src repeat
mkdir recheck
cp -r work/base-run/outcomes recheck/
sed 's@/trial/src@/trial/repeat@' /day/sg12/config.json >repeat.json
plan() {
    core step plan --config /trial/repeat.json --work /trial/recheck --out /trial/replan.json
}
mv z3/usr/bin/z3 saved
trap 'mv saved z3/usr/bin/z3' EXIT
if plan >missing-recheck.log 2>&1; then exit 1; fi
grep -F '/trial/z3/usr/bin/z3' missing-recheck.log
test ! -e replan.json
mv saved z3/usr/bin/z3
trap - EXIT
plan >repeat.log
sed "s@/trial/recheck/plan-run.json@/trial/work/base-run/plan-run.json@" replan.json >normalized.json
cmp plan.json normalized.json
echo 'same plan'
