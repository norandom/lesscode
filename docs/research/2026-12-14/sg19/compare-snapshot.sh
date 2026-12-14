#!/bin/bash
set -eu
cd /trial/src
out=/trial/comparison
git restore trial-note.txt
test -z "$(git status --porcelain --untracked-files=all)"
work=/trial/work-late
date -u -Is >"$out/late.start"
rc=0
SG19_CHANGED_FIXTURE=1 timeout 900 core step plan --config /day/sg12/config.json --work "$work" --out "$out/late.json" >"$out/late.log" 2>&1 || rc=$?
date -u -Is >"$out/late.end"
echo "$rc" >"$out/late.exit"
git status --porcelain --untracked-files=all >"$out/late.status"
git diff >"$out/late.diff"
python3 /trial/identities.py >"$out/late-inputs.json"
if test -f "$work/plan-run.json"; then cp "$work/plan-run.json" "$out/late-run.json"; fi
for arm in clean unrelated late; do
    python3 /trial/capture.py "/trial/work-$arm/base-tree" >"$out/$arm-tree.json"
done
rc=0
timeout 240 cargo nextest run --locked --manifest-path model/Cargo.toml --test measure --no-run >"$out/live-build.log" 2>&1 || rc=$?
echo "$rc" >"$out/live-build.exit"
