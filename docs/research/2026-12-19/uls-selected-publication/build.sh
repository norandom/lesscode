set -euo pipefail
cd "$V"
docker run --rm --cpus=3 --memory=3g -u "$(id -u):$(id -g)" -v "$V:/trial" -v "$V/cargo:/cargo" -e HOME=/trial -e CARGO_HOME=/cargo -e CARGO_PROFILE_DEV_DEBUG=0 -e CARGO_INCREMENTAL=0 -e RUSTC_WRAPPER=/trial/wait.sh -w /trial rust:1.98.1-bookworm cargo build --locked --manifest-path native/Cargo.toml --bin lesscode-core > "build-$1.log" 2>&1 || { tail -42 "build-$1.log";exit 1; }
cp native/target/debug/lesscode-core core
sha256sum core;date -Iseconds
