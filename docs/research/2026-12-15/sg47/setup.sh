#!/usr/bin/env bash
# Run from the repository root with TRIAL set to a fresh absolute path.
set -euo pipefail
d=${TRIAL:?}
day=docs/research/2026-12-14
today=docs/research/2026-12-15
bash "$day/sg39/setup.sh"
mv "$d/sg38" "$d-archive"
mkdir -p "$d/verifier/src/bin"
cp "$d/src"/Cargo.{lock,toml} "$d/verifier/"
cp "$day/sg42/invoke.rs" "$d/verifier/src/bin/"
bash "$today/sg46/setup.sh"
