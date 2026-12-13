set -eu
export CARGO_NET_OFFLINE=true
test=$(sed -nE 's/^ *\(e[0-4] ([0-3])\).*/\1/p' /trial/sg5/witness.txt |tr -d '\n'|cut -c1-2)
test "$test" = 32
cat /trial/orig-test.rs /trial/census.rs /trial/pin.rs >model/tests/measure.rs
for arm in round original candidate;do
    case "$arm" in
      original) cp /trial/original/measure.rs model/src/measure.rs;;
      *) cp /trial/$arm.rs model/src/measure.rs;;
    esac
    SG4_REPLAY=$test SG4_OUT="/trial/sg5/$arm.jsonl" cargo nextest run --locked --manifest-path model/Cargo.toml --test measure -E 'test(=sg4_census)' >"/trial/sg5/$arm.log" 2>&1
    grep -Fx -f "/trial/sg5/$arm.jsonl" "/trial/$arm.jsonl" >/dev/null
    status=0
    cargo nextest run --locked --manifest-path model/Cargo.toml --test measure -E 'test(=sg5_two_trials_stop_after_the_first_endpoint_failure)' >"/trial/sg5/pin-$arm.log" 2>&1 || status=$?
    if [ "$arm" = round ]; then
        test "$status" != 0
        grep 'the second trial must remain unstarted' "/trial/sg5/pin-$arm.log"
    else
        test "$status" = 0
    fi
    grep Summary "/trial/sg5/pin-$arm.log"
done
cmp /trial/sg5/original.jsonl /trial/sg5/candidate.jsonl
if cmp -s /trial/sg5/original.jsonl /trial/sg5/round.jsonl; then exit 1;fi
cat /trial/orig-test.rs /trial/pin.rs >model/tests/measure.rs
cargo nextest run --locked --manifest-path model/Cargo.toml --no-fail-fast > /trial/sg5/final.log 2>&1
tail -1 /trial/sg5/final.log
