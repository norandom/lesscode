set -eu
cd /trial/src
spec=.kiro/specs/trial
for arm in rounding repair; do
    date -u
    status=0
    timeout 900 sh /day/sg11/step.sh "$arm" || status=$?
    run=/trial/proofs/$(git rev-parse HEAD)
    cp "$spec/verdict.json" "/trial/$arm/"
    ln -s "../proofs/$(git rev-parse HEAD)" "/trial/$arm/proof"
    grep -E '^(witness|length|full differences)' "$run/criterion.log"
    case "$arm" in
      rounding)
        test "$status" = 1
        grep -Fx 'full differences 180' "$run/criterion.log"
        if core step record --declaration "$spec/step.json"; then exit 1; fi
        test ! -e .kiro/steps/ledger.jsonl ;;
      repair)
        test "$status" = 0
        grep -Fx 'full differences 0' "$run/criterion.log" ;;
    esac
done
date -u
