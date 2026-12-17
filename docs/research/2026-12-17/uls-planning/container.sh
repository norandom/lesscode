#!/bin/bash
set -euo pipefail
: "${W:?isolated scratch}" "${J:?kit}"
image=sha256:93ce27a88655056a51dbdd8f5f2d7ddc071c7b0070fb288a37b5a285fc83971e
args=(--cpus 2 --memory 2g)
if [[ $1 == build ]]; then
    args=(--cpus 4 --memory 6g -v "$HOME/.cargo/registry/cache:/trial/cargo/registry/cache:ro" -v "$HOME/.cargo/registry/index:/trial/cargo/registry/index:ro"
        -v "$W/cargo/bin/cargo-nextest:/usr/local/bin/cargo-nextest:ro")
    set -- bash /kit/build.sh
fi
docker run --rm --network none -u "$(id -u):$(id -g)" "${args[@]}" \
    -e HOME=/trial -v "$W:/trial" -v "$J:/kit:ro" -w /trial "$image" "$@"
