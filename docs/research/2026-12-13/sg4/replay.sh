set -eu
export CARGO_NET_OFFLINE=true
word=$(sed -nE 's/^ *\(e[0-4] ([0-3])\).*/\1/p' /trial/fault.answer |tr -d '\n')
test "${#word}" = 5
echo "$word"
cat /trial/orig-test.rs /trial/census.rs >model/tests/measure.rs
for arm in fault original candidate;do
    case "$arm" in
      original) cp /trial/original/measure.rs model/src/measure.rs;;
      *) cp /trial/$arm.rs model/src/measure.rs;;
    esac
    SG4_REPLAY=$word SG4_OUT="/trial/replay-$arm.jsonl" cargo nextest run --locked --manifest-path model/Cargo.toml --test measure -E 'test(=sg4_census)' >"/trial/replay-$arm.log" 2>&1
    grep -Fx -f "/trial/replay-$arm.jsonl" "/trial/$arm.jsonl" >/dev/null
done
cmp /trial/replay-original.jsonl /trial/replay-candidate.jsonl
! cmp -s /trial/replay-original.jsonl /trial/replay-fault.jsonl
cp /trial/orig-test.rs model/tests/measure.rs
