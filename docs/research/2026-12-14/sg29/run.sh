#!/bin/bash
set -euo pipefail
d=${TRIAL:?set TRIAL}
day=docs/research/2026-12-14
mkdir -p "$d"/{cargo,driver/src}
cp "$day/sg27/prepare.py" "$day/sg29/check.sh" "$d/"
# This research variant uses the same restricted operations with a guarded LLP64 width.
sed 's/"unsigned long") => Ok(64)/"unsigned long") => Ok(32)/; s/\&\& bits == 64/\&\& bits == 32/' "$day/sg27/lower.rs" > "$d/driver/src/main.rs"
cp "$day/sg22/Cargo.lock.example" "$d/driver/Cargo.lock"
sed -n '/^\[package\]/,/^TOML$/{ /^TOML$/!p; }' "$day/sg22/replay.sh" > "$d/driver/Cargo.toml"
sed 's/sizeof(unsigned long) == 8/sizeof(unsigned long) == 4 \&\& sizeof(void*) == 8/' "$day/sg27/dictionary.cc" > "$d/dictionary.cc"
SG20_NET=bridge bash "$day/sg20/container.sh" cargo fetch --locked --manifest-path driver/Cargo.toml
docker run --rm --network none -v "$d:/trial" -w /trial \
  -e OWNER_UID="$(id -u)" -e OWNER_GID="$(id -g)" -e HOME=/trial -e CARGO_HOME=/trial/cargo \
  rust:1.98.1-bookworm@sha256:93ce27a88655056a51dbdd8f5f2d7ddc071c7b0070fb288a37b5a285fc83971e bash -ec '
(cd pkgs && sha256sum -c hashes)
DEBIAN_FRONTEND=noninteractive dpkg -i pkgs/*.deb > /tmp/packages.log 2>&1 || { tail -60 /tmp/packages.log; exit 1; }
exec setpriv --reuid="$OWNER_UID" --regid="$OWNER_GID" --clear-groups bash check.sh'
