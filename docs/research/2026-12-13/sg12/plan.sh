set -eu
cd /trial
mkdir proofs
sed '/^git switch/,$d' /day/sg11/setup.sh >init.sh
sh init.sh
plan() {
    core step plan --config /day/sg12/config.json --work /trial/work/base-run --out /trial/plan.json
}
mv z3/usr/bin/z3 saved
trap 'mv saved z3/usr/bin/z3' EXIT
if plan >missing.log 2>&1; then exit 1; fi
grep -F '/trial/z3/usr/bin/z3' missing.log
test ! -e plan.json
mv saved z3/usr/bin/z3
trap - EXIT
plan >plan.log
grep -F '"required": true' plan.json
cd src
git switch -qc step/trial
spec=.kiro/specs/trial
mkdir -p "$spec"
sed '/"criteria":/d' /day/sg11/step.json >"$spec/step.json"
cp ../plan.json "$spec/"
git add -f "$spec"
git commit -qm declare
patch -p1 < /day/sg4/candidate.patch
sed -i 's/above(observed.not_run, trials, NOT_RUN_AT_MOST)/observed.not_run > trials.div_ceil(5)/' model/src/measure.rs
git commit -qam rounding
