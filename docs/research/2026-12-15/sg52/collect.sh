#!/usr/bin/env bash
set -euo pipefail
s=docs/research/2026-12-15
d=${TRIAL:?}
w=$d/sg46
cmp "$w/before.py" "$s/sg52/before.py"
cmp "$w/publish.sh" "$s/sg52/publish.sh"
git -C "$w/publication" bundle verify "$w/out/publication.bundle" > "$w/out/publication-bundle.log" 2>&1
sed -e 's/{capture,exercise,challenge,check/{before,capture,exercise,challenge,check/' \
    -e 's|^sha256sum "$s"/sg51/|sha256sum "$s"/sg52/*.{rs,py,sh,md} "$s"/sg51/receipts.tar.xz "$s"/sg51/|' \
    -e 's/bind.rs live.rs discover.rs/bind.rs live.rs completion.rs discover.rs/' "$s/sg51/collect.sh" | bash
