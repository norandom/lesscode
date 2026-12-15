#!/usr/bin/env bash
set -euo pipefail
export TRIAL=${1:?}/work
cp docs/research/2026-12-15/sg56/*.rs "$TRIAL/engine/src/"
bash docs/research/2026-12-14/sg20/container.sh bash -ec 'cargo build --offline --locked --manifest-path engine/Cargo.toml && cp engine/target/debug/lesscode-core gate'
