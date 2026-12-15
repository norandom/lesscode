#!/usr/bin/env bash
set -euo pipefail
s=docs/research/2026-12-15
d=${TRIAL:?}
w=$d/sg46
cp "$w/reference.rs" "$w/out/"
cp "$s/sg55/compare.py" "$w/compare55.py"
python3 -B "$w/compare55.py" "$w" "$d/r287" | tee "$w/out/comparison.log"
sed -e 's/{substitute,inject/{compare55,driver,model_test,substitute,inject/' \
    -e 's|^sed -e |sed -e \x27s/replay,probe,criterion,lower/replay,probe/\x27 -e |' \
    -e 's|sha256sum "$s"/sg54/|sha256sum "$s"/sg55/*.{rs,py,sh,md} "$s"/sg54/receipts.tar.xz "$s"/sg54/|' \
    -e 's/observers.rs completion.rs/observers.rs model.rs criterion.rs completion.rs/' "$s/sg54/collect.sh" | bash
