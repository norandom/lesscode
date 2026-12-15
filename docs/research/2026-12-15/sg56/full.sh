#!/usr/bin/env bash
# Run in the disposable full checkout, with a locked Cargo registry.
set -euo pipefail
export TRIAL=${1:?}
bash docs/research/2026-12-14/sg20/container.sh bash -ec 'cd model && cargo nextest run --locked --offline --test measure --no-fail-fast -j 5'
