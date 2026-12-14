#!/bin/bash
# From the repository root, set TRIAL to a new absolute scratch directory.
set -eu
R=$PWD/docs/research/2026-12-14/sg14
. docs/research/2026-12-13/sg12/prepare.sh
cp "$R"/{cases.sh,batch.sh,scheduling.patch,step.patch,lower.patch,split.py,research-lock.patch} "$R/../sg4/private.patch" "$D/"
cp "$R/../sg4-solver/adapter.patch" "$D/r243.patch"
container none bash -ec '
export RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu
dpkg-deb -x libc.deb glibc
dpkg-deb -x z3.deb z3
sh /day/sg11/preflight.sh
sed "/^git switch/,\$d" /day/sg11/setup.sh >init.sh
sh init.sh
cp -r src engine
(cd engine && git apply /day/sg12/native.patch && patch -p1 <../step.patch && patch -p1 <../scheduling.patch)
cp src/model/src/measure.rs reference.rs
cp src/model/src/repair.rs reference-repair.rs
(cd lower/src && patch -p1 <../../r243.patch)
python3 split.py
(cd lower/src && patch -p1 <../../lower.patch)
(cd engine && patch -p1 <../research-lock.patch)
cargo build --locked --manifest-path lower/Cargo.toml
cargo build --locked --manifest-path engine/native/Cargo.toml --bin lesscode-core --example toy_check
(cd engine/native && cargo nextest run --locked --test step_plan --test step_check --test step_guard --test step_declaration) >schedule-tests.log 2>&1
tail -2 schedule-tests.log
cp target/debug/lesscode-core bin/core
cargo nextest run --locked --manifest-path src/model/Cargo.toml --test measure --no-run
mkdir proofs results
git -C src rev-parse HEAD >original-tip
bash batch.sh >batch.log
cat batch.log
for a in original renamed private; do grep -F "1365 histories matched" "results/$a/verdict.json"; done
grep -F "unsupported measurement transition or TrialCounts::add write" results/private/write.log'
