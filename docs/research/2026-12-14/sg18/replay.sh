#!/bin/bash
# From the repository root, set TRIAL to a fresh absolute scratch path.
set -eu
source docs/research/2026-12-13/sg12/prepare.sh
R=$PWD/docs/research/2026-12-14
cp "$R"/sg14/{scheduling.patch,step.patch,lower.patch,split.py,research-lock.patch} "$R/sg4/private.patch" "$R/sg16/source.patch" "$R/sg17/identities.py" "$R"/sg18/{compare.sh,preflight.patch} "$D/"
cp "$R/sg4-solver/adapter.patch" "$D/r243.patch"
sed -n '/^export RUSTUP_TOOLCHAIN=/,/^cp target\/debug\/lesscode-core bin\/core/p' "$R/sg14/replay.sh" |
    sed '/^cp src\/model\/src\/measure.rs/i (cd engine \&\& patch -p1 <../source.patch \&\& patch -p1 <../preflight.patch)' >"$D/build.sh"
container none bash -ec 'source build.sh && bash compare.sh'
