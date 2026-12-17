#!/bin/bash
set -euo pipefail
: "${K:?kit}" "${W:?isolated scratch}"
image=sha256:93ce27a88655056a51dbdd8f5f2d7ddc071c7b0070fb288a37b5a285fc83971e
docker run --rm --network none --cpus 2 --memory 2g -u "$(id -u):$(id -g)" \
  -e HOME=/trial -e CARGO_HOME=/trial/cargo -e PYTHONDONTWRITEBYTECODE=1 \
  -v "$W:/trial" -v "$K:/kit:ro" -w /trial \
  -v "$HOME/.cargo/registry/cache:/trial/cargo/registry/cache:ro" \
  -v "$HOME/.cargo/registry/index:/trial/cargo/registry/index:ro" "$image" "$@"
