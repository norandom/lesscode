#!/usr/bin/env bash
# Full crate and its native path dependency, including the original integration tests.
set -euo pipefail
x=${1:?}
g=docs/research/2026-12-15/sg56
dest="$x/full/model"
for side in unprotected protected; do
    cp "$x/base/full/model/tests/measure.rs" "$dest/tests/"
    if [[ $side = protected ]]; then cat "$g/pin.rs" >> "$dest/tests/measure.rs"; fi
    for name in original fault literal clean; do
        if test "$name" = original; then
            cp "$x/base/full/model/src/measure.rs" "$dest/src/"
        else
            cp "$x/final/edits/$name.rs" "$dest/src/measure.rs"
        fi
        log="$x/final/full-$side-$name.log"
        sha256sum "$dest/src/measure.rs" "$dest/tests/measure.rs" > "$log"
        rc=0
        timeout 600 bash "$g/full.sh" "$x/full" >> "$log" 2>&1 || rc=$?
        grep 'Summary ' "$log" | tail -1
        if [[ $side = unprotected ]]; then
            test "$rc" = 0; grep -q '18 passed, 0 skipped' "$log"
        elif [[ $name = original || $name = clean ]]; then
            test "$rc" = 0; grep -q '19 passed, 0 skipped' "$log"
        else
            test "$rc" = 100; grep -q '18 passed, 1 failed, 0 skipped' "$log"
            grep -q 'FAIL .*one_completed_trial' "$log"
        fi
    done
done
