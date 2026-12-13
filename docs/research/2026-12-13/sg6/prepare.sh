# In a disposable /trial with the SG4 checkout under src and research day under day.
set -eu
cd /trial
mkdir -p arms src/model/examples
for a in base shared rounding helper rename; do
    mkdir -p "arms/$a"
    cp src/model/src/measure.rs src/model/src/guard.rs "arms/$a/"
    if [ "$a" != base ]; then
        patch -s -d "arms/$a" -p3 < day/sg4/candidate.patch
    fi
done
sed -i 's/above(observed.not_run, trials, NOT_RUN_AT_MOST)/observed.not_run > trials.div_ceil(5)/' arms/rounding/measure.rs
sed -i 's/attempts.len() == 1/attempts.len() == 2/' arms/helper/guard.rs
sed -i 's/\<observed\>/tally/g' arms/rename/measure.rs
# Extract the scripted call helpers and the unchanged SG4 observation procedure.
{
    cat <<'RUST'
use lesscode_model::measure::{Measured, measure};
use lesscode_model::repair;
use lesscode_model::guard::TrialCounts;
use lesscode_model::taskset::{Task, TaskSet};
use lesscode_model::{CallError, CallRequest, Reply, Sent, Stop};
use serde_json::{Value,json};
use std::collections::VecDeque;
RUST
    sed -n '124,184p' orig-test.rs
    echo 'fn visit(word: &str, empty: bool) -> Value {'
    sed -n '/let mut set = two_tasks()/,/^        writeln!(out/ { /writeln!(out/!p; }' day/sg4/census.rs
    echo 'row }'
    cat day/sg6/runner.rs
} > src/model/examples/sg6.rs
cat orig-test.rs day/sg4/census.rs >src/model/tests/measure.rs
export CARGO_NET_OFFLINE=true
cd src
for a in base shared rounding helper rename;do
    cp /trial/arms/$a/*.rs model/src/
    SG4_OUT=/trial/arms/$a/records.jsonl cargo nextest run --locked --manifest-path model/Cargo.toml --test measure -E 'test(=sg4_census)' >"/trial/$a.log" 2>&1
    cargo build --locked --manifest-path model/Cargo.toml --example sg6 >>"/trial/$a.log" 2>&1
    cp /trial/target/debug/examples/sg6 /trial/arms/$a/run
    sha256sum /trial/arms/$a/records.jsonl
done
