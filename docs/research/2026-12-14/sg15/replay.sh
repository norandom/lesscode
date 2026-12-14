#!/bin/bash
# Run from repository root with TRIAL set to a fresh absolute scratch path.
set -eu
source docs/research/2026-12-13/sg12/prepare.sh
R=$PWD/docs/research/2026-12-14
cp "$R"/sg14/{scheduling.patch,step.patch,lower.patch,split.py,research-lock.patch} "$R/sg4/private.patch" "$R/sg15/compare.sh" "$D/"
cp "$R/sg4-solver/adapter.patch" "$D/r243.patch"
# Reuse the exact SG14 engine build and preflight, stopping before its cases.
sed -n '/^export RUSTUP_TOOLCHAIN=/,/^cp target\/debug\/lesscode-core bin\/core/p' "$R/sg14/replay.sh" >"$D/build.sh"
container none bash -ec 'source build.sh && bash compare.sh'
