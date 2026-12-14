#!/usr/bin/env bash
set -euo pipefail
export CARGO_NET_OFFLINE=true
python3 variants.py
cd reply
git init -q -b main
git config user.name "Research"
git config user.email study@localhost
echo /target/ > .gitignore
git add .
git commit -qm baseline
r=/trial/results/sg38
cargo nextest run --locked --test repair > "$r/original.tests" 2>&1
cargo build --locked
cp target/debug/lesscode-model /trial/original
core deconvolute measure-scope --lang rust --root . --file src/lib.rs --file src/main.rs --file src/request.rs --file src/error.rs --file src/repair.rs > "$r/original.metrics"
cat > /trial/config.json <<'JSON'
{"language":"rust","source_root":"/trial/reply","files":["src/lib.rs","src/main.rs","src/request.rs","src/error.rs","src/repair.rs"],"functions":{"src/lib.rs":[],"src/main.rs":[],"src/request.rs":[],"src/error.rs":[],"src/repair.rs":["with_repairs"]},"test_paths":["tests/"],"test":["cargo","nextest","run","--locked","--test","repair"],"timeout_floor_s":60,"timeout_ceiling_s":240,"workers":1,"invalid_output_patterns":["could not compile"],"runner_evidence_patterns":["Summary ["]}
JSON
timeout 900 core step plan --config /trial/config.json --work /trial/plan-work --out "$r/plan.json" > "$r/plan.log" 2>&1
