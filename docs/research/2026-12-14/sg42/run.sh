#!/usr/bin/env bash
# From the repository root with TRIAL set to a new absolute scratch directory.
set -euo pipefail
day=docs/research/2026-12-14
s="$day/sg42"
d=${TRIAL:?}
test ! -e "$d-archive"
bash "$day/sg39/setup.sh"
bash "$s/prepare.sh"
cp "$s"/{reply.py,pair.sh} "$d/"
bash "$day/sg20/container.sh" bash pair.sh > "$d/results/sg39/pair.log" 2>&1
bash "$s/finish.sh"
bash "$s/collect.sh"
