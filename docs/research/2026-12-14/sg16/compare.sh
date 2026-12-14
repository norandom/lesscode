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
python3 - <<'PYTHON' >"$out/selected.json"
import hashlib
import json
import subprocess

selected = {}
with open("/day/sg12/config.json") as config:
    for path in json.load(config)["files"]:
        blob = subprocess.check_output(["git", "rev-parse", f"HEAD:{path}"], text=True).strip()
        data = subprocess.check_output(["git", "cat-file", "blob", blob])
        selected[path] = {"blob": blob, "sha256": hashlib.sha256(data).hexdigest()}
print(json.dumps(selected, sort_keys=True))
PYTHON
for arm in clean dirty unrelated; do
    case "$arm" in
        dirty) sed -i '/pub fn measure(/i // Source identity control.' model/src/measure.rs ;;
        unrelated) git restore model/src/measure.rs; echo 'edited' >>trial-note.txt ;;
    esac
    git diff >"$out/$arm.diff"
    git diff --name-only >"$out/$arm.paths"
    work="/trial/work-$arm"
    rc=0
    timeout 900 core step plan --config /day/sg12/config.json --work "$work" --out "$out/$arm.json" >"$out/$arm.log" 2>&1 || rc=$?
    echo "$rc" >"$out/$arm.exit"
    if test "$arm" = dirty; then
        test "$rc" -ne 0
        grep -F "dirty planning input: model/src/measure.rs differs from $(cat "$out/base")" "$out/$arm.log"
        test ! -e "$out/$arm.json"
        test ! -e "$work"
        echo 'no plan or mutation work directory' >"$out/dirty.outputs"
    else
        test "$rc" = 0
        cp "$work/plan-run.json" "$out/$arm-run.json"
    fi
done
cp /trial/schedule-tests.log "$out/"
