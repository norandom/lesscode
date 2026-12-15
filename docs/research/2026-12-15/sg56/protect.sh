#!/usr/bin/env bash
# Inside SG20, on the linked step.
set -euo pipefail
cd /trial/repo
git restore --source main -- src/measure.rs
git commit -qm 'Restore original decisions before pinning' -- src/measure.rs
cat /trial/pin.rs /trial/pin-io.rs >> tests/measure.rs
cargo nextest run --locked --offline --test measure > /trial/a/pin-base.log 2>&1
git commit -qm 'Pin zero, shortest positive case and accepted one-trial replay' -- tests/measure.rs
git rev-parse HEAD > /trial/a/pin.rev
# On independent copies, confirm that protection catches both public effects.
for bad in call early; do
    mkdir "/trial/test-$bad"
    git archive HEAD | tar xf - -C "/trial/test-$bad"
    cp "/trial/edits/$bad.rs" "/trial/test-$bad/src/measure.rs"
    rc=0
    CARGO_TARGET_DIR=/trial/target-pin cargo nextest run --locked --offline --no-fail-fast --manifest-path "/trial/test-$bad/Cargo.toml" --test measure > "/trial/a/pin-$bad.log" 2>&1 || rc=$?
    test "$rc" = 100
done
grep -q 'FAIL .*the_observer_is_quiet' /trial/a/pin-call.log
grep -q 'FAIL .*one_completed_trial' /trial/a/pin-early.log
if /trial/gate probe stale > /trial/a/stale.log 2>&1; then exit 1; fi
test ! -e /trial/out/stale/query.smt2
cp /trial/a/threshold-plan.json /trial/a/unprotected-plan.json
core step plan --config /trial/a/scope.json --work /trial/protected-plan --out /trial/a/threshold-plan.json
/trial/gate plan /trial/solver/usr/bin/z3
if cmp -s /trial/selected.json /trial/a/initial.json; then exit 1; fi
cp /trial/selected.json /trial/a/protected.json
cp /trial/issued.json .kiro/specs/thresholds/step.json
git commit -qm 'Require the same domain against the protected tests' -- .kiro
for name in fault literal clean; do
    cp "/trial/edits/$name.rs" src/measure.rs
    git commit -qm "Verify $name with the regression pin" -- src/measure.rs
    if test "$name" = clean; then
        bash /trial/check.sh repair 0
    else
        bash /trial/check.sh "pinned-$name" 1
        mv .kiro/specs/thresholds/verdict.json "/trial/a/pinned-$name/raw-verdict.json"
        if test -f .kiro/specs/thresholds/evidence.json; then
            mv .kiro/specs/thresholds/evidence.json "/trial/a/pinned-$name/raw-evidence.json"
        fi
    fi
done
