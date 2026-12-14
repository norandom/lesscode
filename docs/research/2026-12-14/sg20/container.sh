#!/bin/bash
set -eu
d=${TRIAL:?set TRIAL to the absolute experiment directory}
exec docker run --rm --network "${SG20_NET:-none}" -u "$(id -u):$(id -g)" -v "$d:/trial" -w /trial \
  -e CARGO_HOME=/trial/cargo -e HOME=/trial -e CARGO_PROFILE_TEST_DEBUG=0 -e CARGO_PROFILE_DEV_DEBUG=0 \
  -e PATH=/trial:/usr/local/cargo/bin:/usr/local/bin:/usr/bin:/bin -e SG20_SOCKET=/trial/adapter.sock \
  rust:1.98.1-bookworm@sha256:93ce27a88655056a51dbdd8f5f2d7ddc071c7b0070fb288a37b5a285fc83971e "$@"
