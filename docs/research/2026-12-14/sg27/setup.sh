#!/bin/bash
set -euo pipefail
d=${TRIAL:?set TRIAL to a new absolute scratch directory}
[[ "$d" = /* ]]
mkdir "$d"
mkdir -p "$d"/{llvm,compiler,driver/src,results,cargo}
old=docs/research/2026-12-13
curl -fsSL https://codeload.github.com/madler/zlib/tar.gz/51b7f2abdade71cd9bb0e7a373ef2610ec6f9daf -o "$d/zlib.tgz"
curl -fsSL https://deb.debian.org/debian/pool/main/z/z3/z3_4.8.12-3.1_amd64.deb -o "$d/z3.deb"
for pkg in clang-14 libllvm14 libclang-cpp14; do
    curl -fsSL "https://deb.debian.org/debian/pool/main/l/llvm-toolchain-14/${pkg}_14.0.6-12_amd64.deb" -o "$d/llvm/${pkg}_1%3a14.0.6-12_amd64.deb"
done
curl -fsSL https://deb.debian.org/debian/pool/main/z/z3/libz3-4_4.8.12-3.1_amd64.deb -o "$d/llvm/libz3-4_4.8.12-3.1_amd64.deb"
(cd "$d" && sha256sum -c "$OLDPWD/$old/sg9/inputs.sha256" --ignore-missing && sha256sum -c "$OLDPWD/$old/sg10/inputs.sha256")
for pkg in "$d"/llvm/*.deb; do dpkg-deb -x "$pkg" "$d/compiler"; done
dpkg-deb -x "$d/z3.deb" "$d/solver"
for arm in baseline candidate adverse; do
    mkdir "$d/$arm"
    tar -xzf "$d/zlib.tgz" --strip-components=1 -C "$d/$arm"
done
cp "$old/sg10"/{probe.c,main.rs} "$d/"
