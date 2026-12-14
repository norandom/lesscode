#!/bin/bash
set -euo pipefail
d=${TRIAL:?set TRIAL to a new absolute scratch directory}
[[ "$d" = /* ]]
mkdir "$d"
mkdir -p "$d"/{results,pkgs}
curl -fsSL https://codeload.github.com/madler/zlib/tar.gz/51b7f2abdade71cd9bb0e7a373ef2610ec6f9daf -o "$d/zlib.tgz"
(cd "$d" && sha256sum -c "$OLDPWD/docs/research/2026-12-13/sg10/inputs.sha256" --ignore-missing)
for arm in baseline candidate adverse; do
    mkdir "$d/$arm"
    tar -xf "$d/zlib.tgz" -C "$d/$arm" --strip-components=1
done
# Download toolchain packages once. All subsequent build and replay commands are offline.
docker run --rm -v "$d/pkgs:/out" rust:1.98.1-bookworm@sha256:93ce27a88655056a51dbdd8f5f2d7ddc071c7b0070fb288a37b5a285fc83971e bash -ec '
apt-get update -qq
apt-get -q -y --no-install-recommends --download-only -o Dir::Cache::archives=/out install g++-mingw-w64-x86-64-posix wine64 clang-14 z3
cd /out
sha256sum ./*.deb > hashes'
(cd "$d/pkgs" && sha256sum -c "$OLDPWD/docs/research/2026-12-14/sg29/packages.sha256")
