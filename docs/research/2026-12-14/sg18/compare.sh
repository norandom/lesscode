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
test_path=model/tests/measure.rs
added_path=model/tests/preflight_added.rs
for arm in clean edited added deleted unrelated; do
    case "$arm" in
        edited) echo '// Selected test identity control.' >> "$test_path" ;;
        added) git restore "$test_path"; echo '// Membership control.' >"$added_path" ;;
        deleted) rm "$added_path" "$test_path" ;;
        unrelated) git restore "$test_path"; echo 'edited' >>trial-note.txt ;;
    esac
    git diff >"$out/$arm.diff"
    git status --porcelain --untracked-files=all >"$out/$arm.status"
    if test "$arm" = clean || test "$arm" = unrelated; then
        python3 /trial/identities.py >"$out/$arm-inputs.json"
    fi
    rc=0
    work="/trial/work-$arm"
    date -u -Is >"$out/$arm.start"
    timeout 900 core step plan --config /day/sg12/config.json --work "$work" --out "$out/$arm.json" >"$out/$arm.log" 2>&1 || rc=$?
    date -u -Is >"$out/$arm.end"
    echo "$rc" >"$out/$arm.exit"
    if test -e "$work"; then echo present; else echo absent; fi >"$out/$arm.work"
    if test -f "$work/plan-run.json"; then cp "$work/plan-run.json" "$out/$arm-run.json"; fi
done
cp /trial/schedule-tests.log "$out/"
