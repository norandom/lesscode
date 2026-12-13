set -eu
. docs/research/2026-12-13/sg12/prepare.sh
container none sh -ec '
dpkg-deb -x libc.deb glibc
dpkg-deb -x z3.deb z3
cp -r src engine
cd engine
git apply /day/sg12/native.patch
cd native
cp /day/sg13/portable.rs src/step/
sed -i "/^mod smt;/a mod portable;" src/step/mod.rs
sed -i "s/^fn rows(/pub(super) fn rows(/; /pub fn run_record(args: RecordArgs)/a\\
    if args.declaration.as_deref()==Some(\".kiro/specs/trial/step.json\") {return match super::portable::record(\&args){Ok(())=>{println!(\"recorded\");Ok(0)},Err(e)=>{println!(\"refused: {e}\");Ok(1)}};}" src/step/record.rs
sed -i "/let revision = resolve(repo, revision)?;/a\\
    if branch==\"step/trial\" { return Ok((super::portable::guard(repo,\&revision).unwrap_or_else(Standing::Refused),Some(\"trial\".into()))); }" src/step/guard.rs
export RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu
cargo build --locked --bin lesscode-core --example toy_check
cp /trial/target/debug/lesscode-core /trial/bin/core
sha256sum /trial/bin/core Cargo.lock /trial/src/model/Cargo.lock /trial/z3/usr/bin/z3 > /trial/build.sha256
cargo nextest run --locked --test step_plan --test step_check --test step_guard --test step_declaration
cargo nextest run --locked --manifest-path /trial/src/model/Cargo.toml --test measure --no-run
' >"$D/tests.log" 2>&1
tail -3 "$D/tests.log"
