#!/bin/bash
# Run after setup.sh succeeded. Nothing from the offline scorer is mounted here.
set -euo pipefail
day=$PWD/docs/research/2026-12-14
d=${TRIAL:?set TRIAL}
test -f "$d/results/build.end"
test ! -e "$d/results/streams.jsonl"
cp "$day/sg21"/{adapter.py,search.patch,generate.sh} "$d/"
(cd "$d" && patch --fuzz=0 -o gen/src/main.rs main.rs <search.patch)
bash "$day/sg20/container.sh" bash -ec '
sha256sum -c results/setup.sha256
manifest=src/tools/guide-optimizer/Cargo.toml
src=src/tools/guide-optimizer/src/adapter.rs
python3 adapter.py suite
sha256sum "$src" >results/training-source.sha256
cargo nextest run --locked --manifest-path "$manifest" >results/suite-training.log 2>&1
for log in results/suite-{clean,training}.log; do
    grep -F "3 tests run: 3 passed, 0 skipped" "$log"
    grep -F "adapter::trials::a_call_the_budget_stops_is_recorded_as_not_run" "$log"
    grep -F "adapter::trials::a_reply_that_was_cut_off_or_refused_is_never_admitted" "$log"
done
python3 adapter.py observed
cargo nextest run --locked --manifest-path "$manifest" --no-run >results/probe-build.log 2>&1
cargo build --manifest-path gen/Cargo.toml --locked >results/search-build.log 2>&1
sha256sum adapter.py generate.sh search.patch "$src" gen/src/main.rs gen/target/debug/sg20-hybrid >results/generation.sha256
date -u -Is >results/search.start
bash with-adapter.sh results/adapter.log gen/target/debug/sg20-hybrid
date -u -Is >results/search.end
sha256sum results/streams.jsonl | cut -d " " -f1 >results/stream.sha256
cat results/stream.sha256'
