#!/bin/bash
set -eu
cd /trial/src
patch -s -p1 </trial/private.patch
echo 'Scope control' > trial-note.txt
git add -u
git add trial-note.txt
git commit -qm 'private accounting module and scope control'
out=/trial/comparison
mkdir "$out"
git rev-parse HEAD >"$out/base"
for arm in clean dirty unrelated; do
    case "$arm" in
        dirty) echo '// Selected test identity control.' >> model/tests/measure.rs ;;
        unrelated) git restore model/tests/measure.rs; echo 'edited' >>trial-note.txt ;;
    esac
    git diff >"$out/$arm.diff"
    git status --porcelain --untracked-files=all >"$out/$arm.status"
    python3 /trial/identities.py >"$out/$arm-inputs.json"
    rc=0
    work="/trial/work-$arm"
    date -u -Is >"$out/$arm.start"
    timeout 900 core step plan --config /day/sg12/config.json --work "$work" --out "$out/$arm.json" >"$out/$arm.log" 2>&1 || rc=$?
    date -u -Is >"$out/$arm.end"
    echo "$rc" >"$out/$arm.exit"
    if test -f "$work/plan-run.json"; then cp "$work/plan-run.json" "$out/$arm-run.json"; fi
done
cp /trial/schedule-tests.log "$out/"
