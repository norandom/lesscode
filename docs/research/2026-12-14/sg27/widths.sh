#!/bin/bash
set -euo pipefail
export LD_LIBRARY_PATH=/trial/compiler/usr/lib/x86_64-linux-gnu
clang=/trial/compiler/usr/bin/clang-14
for target in x86_64-linux-gnu x86_64-pc-windows-msvc; do
    "$clang" -target "$target" -dM -E -x c /dev/null > "results/$target.defines"
done
supported() {
    local f=$1
    grep -qx '#define __CHAR_BIT__ 8' "$f" &&
    grep -qx '#define __SIZEOF_LONG__ 8' "$f" &&
    grep -qx '#define __SIZEOF_INT__ 4' "$f" &&
    grep -qx '#define __SIZEOF_SHORT__ 2' "$f"
}
supported results/x86_64-linux-gnu.defines
if supported results/x86_64-pc-windows-msvc.defines; then exit 1; fi
grep -qx '#define __SIZEOF_LONG__ 4' results/x86_64-pc-windows-msvc.defines
