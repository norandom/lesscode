#!/usr/bin/env bash
# Run at the repository root with TRIAL set to a fresh absolute scratch path.
set -euo pipefail
x=${TRIAL:?}
test "${x:0:1}" = /
mkdir "$x"
g=docs/research/2026-12-15/sg56
c=docs/research/2026-12-14/sg20/container.sh
mkdir -p "$x"/{full,base/full,final,archive,metrics}
git archive 5140161 model native .kiro/vocabulary.toml | tar xf - -C "$x/full"
git archive 5140161 model | tar xf - -C "$x/base/full"
cp "$(command -v cargo-nextest)" "$x/full/"
tar xf docs/research/2026-12-14/sg36/receipts.tar.xz -C "$x/archive"
python3 -B docs/research/2026-12-14/sg36/audit.py "$x/archive/sg36" > "$x/sg36.log"
TRIAL="$x/stream" bash docs/research/2026-12-14/sg37/run.sh > "$x/stream.log" 2>&1
SG20_NET=bridge TRIAL="$x/full" bash "$c" cargo fetch --locked --manifest-path model/Cargo.toml
bash "$g/setup.sh" "$x" > "$x/setup.log" 2>&1
mv "$x/work" "$x/final/"
bash "$g/sequence.sh" "$x/final"
bash "$g/suite.sh" "$x"
python3 -B "$g/audit.py" "$x/final/work"
python3 -B "$g/cost.py" "$x"
