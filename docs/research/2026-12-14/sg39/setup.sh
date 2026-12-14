#!/usr/bin/env bash
set -euo pipefail
day=docs/research/2026-12-14
d=${TRIAL:?use a fresh directory under ~/.cache/lesscode}
echo "1e74fb90140c0c62e12391d2d7eadf892ff618bf83147c738127320faa73a7d8  $day/sg38/receipts.tar.xz" | sha256sum -c -
bash "$day/sg28/setup.sh"
bash "$day/sg38/setup.sh"
tar xf "$day/sg38/receipts.tar.xz" -C "$d"
cp "$day"/sg38/{criterion,lower,audit}.py "$d/"
cd "$d"
(cd sg38 && sha256sum -c --quiet SHA256SUMS)
sha256sum -c sg38/tools.sha256
python3 audit.py sg38
git clone -q --mirror sg38/specimen.bundle history
git clone -q -b main history checkout
cd checkout
git switch -qc step/replies "$(git rev-parse origin/step/replies^)"
mv ../reply ../unused-setup
cd ..
mv checkout reply
