#!/bin/bash
set -euo pipefail
cd /trial/native
export RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu
export CARGO_HOME=/trial/cargo
date -u -Ins
rustc -V; cargo -V; cargo nextest --version; git --version; python3 -V
cat /kit/sites.rs >> src/adapters/driver/run_command.rs
sed -i '/^pub fn run_plan(mut args:/a\    let started = std::time::Instant::now();
    /^pub fn run_plan(mut args:/,/let showing = begin/ {
      /let pack = embedded/r /kit/decision.rs
    }' src/step/plan.rs
test "$(grep -c 'decision\["elapsed_us"\]' src/step/plan.rs)" = 1
export CARGO_PROFILE_DEV_DEBUG=0 CARGO_BUILD_JOBS=4 CARGO_NET_OFFLINE=true
timeout 600 cargo build --locked --offline --bin lesscode-core
sha256sum target/debug/lesscode-core src/{adapters/driver/run_command,step/plan}.rs
date -u -Ins
timeout 600 cargo nextest run --locked --offline --lib -E 'test(covered_fixture_stays_required_when_solver_missing)'
date -u -Ins
