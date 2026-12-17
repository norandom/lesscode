set -eu
export RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu CARGO_INCREMENTAL=0 CARGO_PROFILE_DEV_DEBUG=0
export CARGO_HOME=/trial/local PATH=/trial/tools:$PATH
cd source/native
date -u
rustc -Vv; cargo -V; cargo nextest --version
timeout 420 cargo build --locked --offline --bin lesscode-core -j2
cp target/debug/lesscode-core ../../tools/core
cd ../..
date -u
sha256sum tools/core tools/prior
wc -c tools/core tools/prior
nm tools/core | grep -E ' T tree_sitter_(java|javascript|python|rust|typescript)$'
