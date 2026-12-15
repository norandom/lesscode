#!/usr/bin/env bash
# Isolated model checks on the original test tree, with the original selected plan.
set -euo pipefail
cd /trial/repo
git switch -qc controls HEAD
for name in clean rename write call branch early shared; do
    src="$name"
    if test "$name" = shared; then src=clean; fi
    cp "/trial/edits/$src.rs" src/measure.rs
    git commit -qm "$name coverage control" -- src/measure.rs
    git rev-parse HEAD > "/trial/a/$name.rev"
    code=0
    timeout 600 /trial/gate probe "$name" > "/trial/a/$name.log" 2>&1 || code=$?
    echo "$name $code"
    p="/trial/out/$name"
    test -s "$p/differences.json"
    if [[ $name = clean || $name = rename ]]; then
        test "$code" = 0
        test "$(cat "$p/query.out")" = unsat
        test "$(cat "$p/differences.json")" = '[]'
    else
        test "$code" = 101
        test ! -e "$p/query.smt2"
        if test "$name" = early; then
            test "$(cat "$p/differences.json")" != '[]'
        else
            test "$(cat "$p/differences.json")" = '[]'
        fi
        if test "$name" = call; then
            test -s "$p/output-witness.json"
            test ! -s "$p/output-base.stderr"
            test "$(grep -c observed "$p/output-step.stderr")" = 3
        fi
        if test "$name" = shared; then grep -q 'prediction mismatch' /trial/a/shared.log; fi
    fi
done
git switch -q step/thresholds
