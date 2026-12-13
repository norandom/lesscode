# In /trial. Start with the SG4 archive in src and the research date directory in day.
set -eu
cd /trial
mkdir -p lower/src/bin
cp day/sg6/main.rs lower/src/
cp day/sg6/verify.rs lower/src/bin/
cp day/sg6/Cargo.toml.example lower/Cargo.toml
cp day/sg6/Cargo.lock.example lower/Cargo.lock
sed '/^fn main()/,$d;s/^fn lower/pub fn lower/;/^use std::fs;/d' day/sg5/lower.rs >lower/src/stop.rs
cargo run --offline --locked --manifest-path lower/Cargo.toml --bin sg6-lower >lower.out
