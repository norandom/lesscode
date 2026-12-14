#!/bin/bash
set -eu
cd /trial/src
patch -s -p1 < /trial/private.patch
git add -u
git commit -qm 'private accounting module'
out=/trial/comparison
mkdir "$out"
git rev-parse HEAD >"$out/base"
for arm in clean dirty; do
    if test "$arm" = dirty; then
        sed -i '/pub fn measure(/i // Source identity control.' model/src/measure.rs
    fi
    git diff >"$out/$arm.diff"
    git hash-object model/src/measure.rs >"$out/$arm.blob"
    sha256sum model/src/measure.rs >"$out/$arm.sha256"
    cp model/src/measure.rs "$out/$arm-measure.rs"
    timeout 900 core step plan --config /day/sg12/config.json --work "/trial/work-$arm" --out "$out/$arm.json" >"$out/$arm.log" 2>&1 || { echo "$?" >"$out/$arm.exit"; continue; }
    echo 0 >"$out/$arm.exit"
    cp "/trial/work-$arm/plan-run.json" "$out/$arm-run.json"
done
