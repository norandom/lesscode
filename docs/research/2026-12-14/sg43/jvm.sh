#!/usr/bin/env bash
set -euo pipefail
image=eclipse-temurin@sha256:a23dfdaf46f0fed2a5332565fe504fc02cfe0149ca68f6a58722ab96020cf68d
exec docker run --rm --network none -u "$(id -u):$(id -g)" -v "${TRIAL:?}/java:/study" -w /study "$image" "$@"
