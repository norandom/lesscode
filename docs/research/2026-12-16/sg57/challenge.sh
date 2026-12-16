#!/usr/bin/env bash
# Run only in a disposable copy with a clean committed source.
set -euo pipefail
arm=${1:?base or edit}
out=${2:?external evidence directory}
export CLICOLOR_FORCE=1 COLORTERM=truecolor
file=src/color.rs
git diff --exit-code HEAD -- "$file"
git show HEAD:"$file" > "$out/$arm.rs"
trap 'cat "$out/$arm.rs" > "$file"' EXIT
run_suite() {
    local rc=0 log="$out/$arm-$1.log"
    timeout 180 cargo nextest run --color never --locked --offline --test-threads 4 --no-fail-fast >"$log" 2>&1 || rc=$?
    grep 'Summary \[' "$log"
    case "$rc" in
        0) [[ "$1" != pinned-* ]] ;;
        100) grep -q 'FAIL ' "$log"
             if [[ "$1" == pinned-* ]]; then grep -q 'FAIL .*colored::palette palette' "$log"; fi ;;
        *) exit "$rc" ;;
    esac
}
for fault in code red blue; do
    case "$arm-$fault" in
        base-code|edit-code) change='s/"96"/"95"/' ;;
        base-red) change='s/Red => TrueColor { r: 205, g: 0, b: 0 }/Red => TrueColor { r: 206, g: 0, b: 0 }/' ;;
        edit-red) change='s/(Red, 205, 0, 0)/(Red, 206, 0, 0)/' ;;
        base-blue) change='s/bd.pow(2)/0/' ;;
        edit-blue) change='s/u32::from(b.abs_diff(pb)).pow(2)/0/' ;;
        *) exit 2 ;;
    esac
    sed "$change" "$out/$arm.rs" > "$file"
    git diff -- "$file" > "$out/$arm-$fault.patch"
    test "$(grep -c '^+[^+]' "$out/$arm-$fault.patch")" = 1
    if [[ -f tests/palette.rs ]]; then
        run_suite "pinned-$fault"
    else
        run_suite "$fault"
    fi
done
