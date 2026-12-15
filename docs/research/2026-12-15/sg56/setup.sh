#!/usr/bin/env bash
set -euo pipefail
x=${1:?}
w="$x/work"
r="$w/repo"
g=docs/research/2026-12-15/sg56
c=docs/research/2026-12-14/sg20/container.sh
m="$x/full/model"
mkdir -p "$r"/{src,tests} "$w"/{a,out,engine/src}
cp -r "$x/stream"/{cargo,cargo-nextest,core,solver,bin,glibc} "$w/"
cp "$m"/src/{error,measure,repair,request}.rs "$r/src/"
sed -e 's/lesscode-core/lesscode-model/' -e 's/"2021"/"2024"/' "$x/stream/src/Cargo.toml" > "$r/Cargo.toml"
sed 's/lesscode-core/lesscode-model/' "$x/stream/src/Cargo.lock" > "$r/Cargo.lock"
echo /target > "$r/.gitignore"
echo 'pub mod error; pub mod measure; pub mod repair; pub mod request; pub mod taskset; pub mod protocol;
pub use error::CallError; pub use request::{CallRequest, Reply, Sent, Stop};' > "$r/src/lib.rs"
{ echo 'use crate::CallRequest;'; sed -n '85,96p' "$m/src/taskset.rs"; } > "$r/src/taskset.rs"
grep '^pub const EXIT_' "$m/src/protocol.rs" > "$r/src/protocol.rs"
{ sed -n '10,11p;13,15p' "$m/tests/measure.rs"; echo 'use lesscode_model::taskset::{Task, TaskSet};'; sed -n '20,299p' "$m/tests/measure.rs"; } > "$r/tests/measure.rs"
{ cat "$g/observer.rs"; sed -n '127,184p' "$m/tests/measure.rs"; } > "$r/src/main.rs"
cp "$x/stream/src/Cargo.toml" "$w/engine/"
cat >> "$w/engine/Cargo.toml" <<'TOML'
syn = { version = "=2.0.119", features = ["full", "visit"] }
quote = "=1.0.47"
proc-macro2 = { version = "=1.0.107", features = ["span-locations"] }
TOML
cp docs/research/2026-12-15/sg46/discover.rs "$w/engine/src/main.rs"
git -C "$r" init -q -b main
git -C "$r" config user.name Study
git -C "$r" config user.email study@localhost
git -C "$r" add .
git -C "$r" commit -qm 'Original measure and scripted observer'
cp "$g/Cargo.lock.example" "$w/engine/Cargo.lock"
SG20_NET=bridge TRIAL="$w" bash "$c" cargo fetch --locked --manifest-path engine/Cargo.toml
TRIAL="$w" bash "$c" bash -ec '
cargo build -q --offline --manifest-path engine/Cargo.toml
cp engine/target/debug/lesscode-core discover
cd repo
cargo nextest run --locked --offline --test measure
discover above > /trial/a/config.json
core step plan --config /trial/a/config.json --work /trial/plan-work --out /trial/a/plan.json'
