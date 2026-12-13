set -eu
export CARGO_NET_OFFLINE=true
testcase() {
    label=$1; shift
    SG4_OUT="/trial/$label.jsonl" cargo nextest run --locked --manifest-path model/Cargo.toml "$@" >"/trial/$label.log" 2>&1 || { tail -12 "/trial/$label.log"; return 1; }
    tail -1 "/trial/$label.log"
}
census() {
    cat /trial/orig-test.rs /trial/census.rs >model/tests/measure.rs
    testcase "$1" --test measure -E 'test(=sg4_census)'
    cp /trial/orig-test.rs model/tests/measure.rs
}
census original
census repeat
cmp /trial/original.jsonl /trial/repeat.jsonl
cp /trial/candidate.rs model/src/measure.rs
testcase clean --no-fail-fast
census candidate
cmp /trial/original.jsonl /trial/candidate.jsonl
cp /trial/fault.rs model/src/measure.rs
testcase mutant --no-fail-fast || grep -q 'tests run:' /trial/mutant.log
census fault
