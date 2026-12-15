#!/usr/bin/env bash
# Retain the actual generated Rust and Python alongside the grouped measurements.
set -euo pipefail
s=docs/research/2026-12-15
w=${TRIAL:?}/sg46
cmp "$w/inject.py" "$s/sg53/inject.py"
cmp "$w/clean.smt2" "$w/live/3/1.smt2"
cp "$w/clean.smt2" "$w/out/substitution.smt2"
sed -e 's/{before,capture/{inject,before,capture/' \
    -e 's|sha256sum "$s"/sg52/|sha256sum "$s"/sg53/*.{rs,py,sh,md} "$s"/sg52/receipts.tar.xz "$s"/sg52/|' \
    -e 's/completion.rs discover.rs/completion.rs relation.rs discover.rs/' "$s/sg52/collect.sh" | bash
