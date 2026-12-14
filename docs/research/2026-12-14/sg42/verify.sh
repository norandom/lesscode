#!/usr/bin/env bash
# Audit decisions from a new extraction. No project execution.
set -euo pipefail
day=docs/research/2026-12-14
s="$day/sg42"
dest=${1:?new absolute path}
mkdir "$dest"
tar xf "$s/receipts.tar.xz" -C "$dest"
(cd "$dest" && sha256sum --quiet -c SUMS)
sha256sum --quiet -c "$dest/sg42/harness.sha256"
sha256sum --quiet -c "$dest/sg39/harness.sha256"
python3 "$day/sg39/audit.py" "$dest/sg39"
python3 "$s/audit.py" "$dest"
git clone -q --mirror "$dest/sg39/trials.bundle" "$dest/history"
git -C "$dest/history" fsck --full --strict --no-dangling
