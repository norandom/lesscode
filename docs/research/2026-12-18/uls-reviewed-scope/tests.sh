set -eu
export RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu CARGO_INCREMENTAL=0 CARGO_PROFILE_DEV_DEBUG=0
export CARGO_HOME=/trial/local PATH=/trial/tools:$PATH CARGO_BUILD_JOBS=2
cd source/native
date -u
timeout 600 cargo nextest run --locked --offline --lib --test driver_admission --test driver_parity \
  --test discovery --test step_guard --no-fail-fast \
  -E 'binary(driver_admission) | binary(driver_parity) | binary(discovery) | binary(step_guard) | test(adapters::driver::tree::) | test(adapters::driver::registry::)'
date -u
