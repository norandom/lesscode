#!/usr/bin/env bash
set -euo pipefail
s=docs/research/2026-12-14/sg43
dest=${1:?new absolute path}
mkdir "$dest"
tar xf "$s/receipts.tar.xz" -C "$dest"
(cd "$dest" && sha256sum --quiet -c SUMS)
sha256sum --quiet -c "$dest/harness.sha256"
python3 "$s/audit.py" "$dest"
