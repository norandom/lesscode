#!/usr/bin/env bash
set -euo pipefail
s=docs/research/2026-12-15
w=${TRIAL:?}/sg46
echo "d350a01dcb732bbec8bb7fb118b6b11aa11f47df6226adcb1a40738402f8f370  $s/sg52/receipts.tar.xz" | sha256sum -c -
tar xOf "$s/sg52/receipts.tar.xz" live/3/1.smt2 > "$w/clean.smt2"
cp "$s/sg53/inject.py" "$w/"
bash "$s/sg49/replay.sh"
