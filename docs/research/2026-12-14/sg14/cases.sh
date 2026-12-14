#!/bin/bash
set -eu
cd /trial/src
layout=$1
out=/trial/results/$layout
mkdir "$out"
git switch -q main
git switch -C main "$(cat /trial/original-tip)"
case "$layout" in
 renamed) sed -i '/pub fn measure(/,/^}/s/\bran\b/completed/g' model/src/measure.rs; git commit -qam 'rename completed local';;
 private) patch -s -p1 </trial/private.patch; git commit -qam 'private accounting module';;
esac
git rev-parse HEAD >"$out/base"
p=/day/sg12/config.json
plan() {
    timeout 900 core step plan --config "$1" --work "/trial/work-$layout/base-run" --out /trial/plan.json
}
mv /trial/z3/usr/bin/z3 /trial/z3.off
trap 'if test -f /trial/z3.off;then mv /trial/z3.off /trial/z3/usr/bin/z3;fi' EXIT
if test "$layout" = private; then
    python3 -c 'import json,sys;p=json.load(open(sys.argv[1]));p["files"].remove("model/src/repair.rs");p["functions"].pop("model/src/repair.rs");json.dump(p,sys.stdout)' "$p" >"$out/missing.json"
    if plan "$out/missing.json" >"$out/missing-helper.log" 2>&1;then exit 2;fi
    grep -F 'missing model/src/repair.rs in accounting scope (Outcome and with_repairs)' "$out/missing-helper.log"
fi
if plan "$p" >"$out/preflight.log" 2>&1;then exit 2;fi
grep '/trial/z3/usr/bin/z3' "$out/preflight.log"
mv /trial/z3.off /trial/z3/usr/bin/z3
plan "$p" >"$out/plan.log" 2>&1
cp /trial/plan.json "$out/"
python3 -c 'import json,sys;p=json.load(open(sys.argv[1]));assert p["smt"]["required"] and not p["incomplete"] and len(p["smt"]["scope"])==7' "$out/plan.json"
git switch -qC step/trial
spec=.kiro/specs/trial
mkdir -p "$spec"
python3 -c 'import json,sys;p=json.load(open(sys.argv[1]));del p["criteria"];p["max_token_growth"]=8;p["focus"]={"model/src/measure.rs":["measure"]};json.dump(p,sys.stdout)' /day/sg11/step.json >"$spec/step.json"
cp /trial/plan.json "$spec/"
git add -f "$spec/plan.json" "$spec/step.json"
git commit -qm declare
sed -i 's/Once more than/When more than/' model/src/measure.rs
git commit -qam 'clarify measure comment'
check() {
    timeout 900 core step check --repo /trial/src --declaration "$spec/step.json" --work "/trial/work-$layout"
}
rc=0
check >"$out/check.log" 2>&1 || rc=$?
cp "$spec/verdict.json" "$out/"
git rev-parse HEAD >"$out/tip"
for side in base step; do
    cp "/trial/work-$layout/$side-run.json" "$out/$side-faults.json"
done
echo "clean $rc"
if test "$layout" = private;then
    sed -i '/self.trials += 1;/a\            self.trials |= 0;' model/src/measure.rs
    git commit -qam 'unsupported write inside add'
    git rev-parse HEAD >"$out/bad-tip"
    bad=0
    check >"$out/write.log" 2>&1 || bad=$?
    cp "$spec/verdict.json" "$out/write-verdict.json"
    for side in base step; do
        cp "/trial/work-$layout/$side-run.json" "$out/bad-$side-faults.json"
    done
    cmp /trial/plan.json "$spec/plan.json"
    test "$bad" = 1
    grep -F 'unsupported measurement transition or TrialCounts::add write' "$out/write.log"
fi
test "$rc" = 0
grep -F '1365 histories matched' "$out/verdict.json"
