set -eu
export RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu CARGO_INCREMENTAL=0 CARGO_PROFILE_DEV_DEBUG=0
export CARGO_HOME=/trial/local PATH=/trial/tools:$PATH CARGO_BUILD_JOBS=2
cd source/native
date -u
timeout 420 cargo nextest run --locked --offline --lib --test driver_admission --no-fail-fast -E 'binary(driver_admission) | test(adapters::driver::tree::) | test(adapters::driver::registry::) | test(step::attempt::) | test(step::verdict::)'
