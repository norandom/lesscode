#!/usr/bin/env bash
# From the repository root with the initial isolated checkout prepared.
set -euo pipefail
x=${1:?}
g=docs/research/2026-12-15/sg56
export TRIAL="$x/work"
w=$TRIAL
c=docs/research/2026-12-14/sg20/container.sh
cp "$g"/{plan.sh,check.sh,issue.sh,controls.sh,protect.sh,publish.py,pin.rs,pin-io.rs} "$w/"
bash "$c" bash plan.sh > "$x/focus.log" 2>&1
bash "$g/build.sh" "$x" > "$x/built.log" 2>&1
bash "$c" bash issue.sh > "$x/issue.log" 2>&1
python3 -B "$g/variants.py" "$x/edits" "$w/repo/src/measure.rs"
sha256sum "$x"/edits/*.rs > "$x/edits.sha256"
for case in missed literal; do
    src=$case
    if test "$case" = missed; then src=fault; fi
    cp "$x/edits/$src.rs" "$w/repo/src/measure.rs"
    git -C "$w/repo" commit -qm "$case trial threshold" -- src/measure.rs
    bash "$c" bash check.sh "$case" 1 > "$x/$case.log" 2>&1
    mkdir "$w/a/$case/raw"
    mv "$w/repo/.kiro/specs/thresholds/"{verdict,evidence}.json "$w/a/$case/raw/"
done
cp -r "$x/edits" "$w/"
bash "$c" bash controls.sh > "$x/controls.log" 2>&1
bash "$c" bash protect.sh > "$x/protect.log" 2>&1
bash "$c" bash -ec 'python3 -Bu publish.py repair; bash check.sh repeat 0; python3 -Bu publish.py repeat' > "$x/publish.log" 2>&1
date -u +%FT%TZ > "$x/end"
