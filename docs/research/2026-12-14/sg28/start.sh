#!/bin/bash
set -euo pipefail
export PATH=/trial:/trial/bin:$PATH
export CARGO_NET_OFFLINE=true
cd /trial/src
git init -q -b main
git config user.name Codex
git config user.email codex@localhost
echo /target/ > .gitignore
git add .
git commit -qm baseline
cargo nextest run --locked --test stream_monitor > /trial/results/baseline.tests 2>&1
cargo build --locked
cp target/debug/lesscode-core /trial/original
core deconvolute measure-scope --lang rust --root . --file src/lib.rs --file src/main.rs --file src/stream_monitor.rs > /trial/results/baseline.metrics
cat > /trial/config.json <<'JSON'
{"language":"rust","source_root":"/trial/src","files":["src/lib.rs","src/main.rs","src/stream_monitor.rs"],"functions":{"src/lib.rs":[],"src/main.rs":[],"src/stream_monitor.rs":["verify_stream_preservation"]},"test_paths":["tests/"],"test":["cargo","nextest","run","--locked","--test","stream_monitor"],"timeout_floor_s":60,"timeout_ceiling_s":240,"workers":1,"invalid_output_patterns":["could not compile"],"runner_evidence_patterns":["Summary ["]}
JSON
timeout 900 core step plan --config /trial/config.json --work /trial/plan-work --out /trial/results/plan.json > /trial/results/plan.log 2>&1 || echo "$?" > /trial/results/plan.exit
git switch -qc step/streams
mkdir -p .kiro/specs/streams
cp /trial/step.json .kiro/specs/streams/step.json
git add .kiro
git commit -qm declare
cat /trial/pin.rs >> tests/stream_monitor.rs
git add tests
git commit -qm 'pin ordered per-sink texts'
cargo nextest run --locked --test stream_monitor > /trial/results/pinned.tests 2>&1
python3 /trial/refactor.py
git add src/stream_monitor.rs
git commit -qm 'accumulate paired text by sink'
git diff main -- src/ > /trial/results/candidate.patch
cargo nextest run --locked --test stream_monitor > /trial/results/candidate.tests 2>&1
cargo build --locked
cp target/debug/lesscode-core /trial/candidate
core deconvolute measure-scope --lang rust --root . --file src/lib.rs --file src/main.rs --file src/stream_monitor.rs > /trial/results/candidate.metrics
