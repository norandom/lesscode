#!/usr/bin/env bash
# From the crate root. Keep binaries and the oracle outside the source tree.
set -euo pipefail
arm=${1:?}
out=${2:?absolute evidence directory}
dir=$(dirname "$(realpath "$0")")
lib=$dir/libcolored.rlib
rustc --edition 2021 --crate-name colored --crate-type lib -O src/lib.rs -o "$lib"
rustc -O --edition 2021 "$dir/palette.rs" --extern colored="$lib" -o "$dir/observe"
sha256sum "$lib" "$dir/observe" "$dir/palette.rs" src/color.rs >"$out/$arm.observer"
for mode in absent truecolor 24bit TRUECOLOR; do
    if [[ $mode == absent ]]; then unset COLORTERM; else export COLORTERM=$mode; fi
    timeout 180 "$dir/observe" "$mode"
done >"$out/$arm.obs"
sed 's/0xcd0000/0xce0000/' "$dir/palette.rs" >"$dir/wrong.rs"
rustc -O --edition 2021 "$dir/wrong.rs" --extern colored="$lib" -o "$dir/wrong"
rc=0
timeout 180 "$dir/wrong" TRUECOLOR >"$out/$arm.wrong" 2>&1 || rc=$?
test "$rc" = 101
grep -F 'TrueColor { r: 103, g: 0, b: 0 }' "$out/$arm.wrong"
