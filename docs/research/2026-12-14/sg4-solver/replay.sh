# Run from repository root with TRIAL set to a new absolute scratch path.
set -eu
P=$PWD/docs/research/2026-12-13
R=$PWD/docs/research/2026-12-14/sg4-solver
sh "$P/sg12/prepare.sh"
D=${TRIAL:?}
cp "$R"/{freeze,adapter.patch,check.sh} "$R/../sg4/private.patch" "$D/"
sed -n '/^container() {/,/^}/p' "$P/sg12/prepare.sh" >"$D/container"
. "$D/container"
container none bash -ec '
dpkg-deb -x libc.deb glibc
dpkg-deb -x z3.deb z3
sh /day/sg11/preflight.sh
sed "/^git switch/,\$d" /day/sg11/setup.sh >init.sh
sh init.sh
cargo nextest run --locked --manifest-path src/model/Cargo.toml --no-fail-fast >test.log 2>&1
cp target/debug/sg6-lower stock-lower
patch -p1 -d lower/src <adapter.patch
bash check.sh >check.log 2>&1
cargo nextest run --locked --manifest-path clean/model/Cargo.toml --no-fail-fast >clean-test.log 2>&1
cat check.log'
