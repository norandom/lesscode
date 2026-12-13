# Linux x86-64. TRIAL must name a new absolute directory.
set -eu
. docs/research/2026-12-13/sg12/prepare.sh
container none sh -ec '
dpkg-deb -x libc.deb glibc
dpkg-deb -x z3.deb z3
cp -r src engine
cargo nextest run --locked --manifest-path src/model/Cargo.toml --test measure --no-run
cd engine
git apply /day/sg12/native.patch
export RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu
cd native
cargo build --locked --bin lesscode-core --example toy_check
cp /trial/target/debug/lesscode-core /trial/bin/core
cargo nextest run --locked --test step_plan --test step_check --test step_guard --test step_declaration' >"$D/tests.log" 2>&1
tail -1 "$D/tests.log"
container none timeout 900 sh /day/sg12/plan.sh
container none timeout 900 sh /day/sg12/replan.sh >"$D/recheck.log"
container none sh /day/sg12/steps.sh >"$D/steps.log"
cat "$D/steps.log"
container none sh /day/sg12/controls.sh >"$D/controls.log"
cat "$D/controls.log"
container none sh /day/sg12/collect.sh
