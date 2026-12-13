set -eu
cd /trial
timeout 900 sh /day/sg12/plan.sh
timeout 900 sh /day/sg12/replan.sh >recheck.log
cd src
spec=.kiro/specs/trial
for arm in rounding A B; do
    date -u
    mkdir "/trial/$arm"
    if test "$arm" = A; then
        sed -i 's/observed.not_run > trials.div_ceil(5)/above(observed.not_run, trials, NOT_RUN_AT_MOST)/' model/src/measure.rs
        git commit -qam repair
    fi
    git rev-parse HEAD >"/trial/$arm/revision"
    cat /proc/sys/kernel/random/uuid >"/trial/$arm/id"
    status=0
    timeout 900 core step check --repo /trial/src --declaration "$spec/step.json" --work /trial/work || status=$?
    cp "$spec/verdict.json" "/trial/$arm/"
    mv "/trial/proofs/$(git rev-parse HEAD)" "/trial/$arm/proof"
    grep -E '^(witness|length|full differences)' "/trial/$arm/proof/criterion.log"
    if test "$arm" = rounding; then
        test "$status" = 1
        grep -Fx 'full differences 180' /trial/rounding/proof/criterion.log
        test ! -e .kiro/steps/ledger.jsonl
    else
        test "$status" = 0
        grep -Fx 'full differences 0' "/trial/$arm/proof/criterion.log"
        for n in 2 3 4; do
            witness=/trial/rounding/proof/run$n/witness-base-edit
            for side in base edit; do
                replay=/trial/$arm/regression-$n-$side.json
                "/trial/$arm/proof/$side/run" "$witness-inputs.json" "$replay"
                cmp "$witness-base.json" "$replay"
            done
        done
    fi
done
cmp /trial/A/revision /trial/B/revision
cd /trial
ln -s B repair
sed '/^cd src/,$d' /day/sg12/controls.sh | sh -e
date -u
