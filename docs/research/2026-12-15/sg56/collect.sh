#!/usr/bin/env bash
# Collect portable results for both the original run and the reviewed repeat.
set -euo pipefail
x=${1:?}
dest="$x/evidence"
g=docs/research/2026-12-15/sg56
mkdir "$dest"
capture() {
    local src=$1 out=$2
    mkdir -p "$out/native" "$out/engine"
    cp -r "$src"/{a,out,active.json,checked.json,runtime.sha256,issued.json,selected.json} "$out/"
    cp -r "$src/engine"/{src,Cargo.toml,Cargo.lock} "$out/engine/"
    for tree in "$src"/{check-*,full-plan,protected-plan}; do
        if test -d "$tree"; then
            local here="$out/native/${tree##*/}"
            mkdir "$here"
            cp "$tree"/*.json "$here/"
            for side in base-run step-run; do
                if test -d "$tree/$side"; then
                    mkdir "$here/$side"
                    find "$tree/$side" -maxdepth 1 -name '*.log' -exec cp -t "$here/$side" {} +
                fi
            done
        fi
    done
    python3 -B "$g/audit.py" "$out" > "$out/validation.log"
}
capture "$x/work" "$dest/first"
capture "$x/final/work" "$dest/reviewed"
cp -r "$x/work/calibrate" "$x/v1/source" "$dest/first/"
cp -r "$x"/{*.log,*.sha256,amendment-start,start,changed,refactor,refactor2,refactor3,config} "$dest/first/"
cp -r "$x/final"/{*.log,*.sha256,start,end} "$dest/reviewed/"
cp -r "$x/metrics" "$x/stream/results/sg37" "$dest/"
sha256sum --quiet -c "$x/final/freeze.sha256"
sha256sum "$g"/*.{rs,sh,py,md,example} docs/research/2026-12-15/sg46/discover.rs \
    docs/research/2026-12-14/sg{20/container.sh,28/setup.sh,36/audit.py,36/receipts.tar.xz,37/run.sh,37/audit.py,37/criterion.py,37/trial.py} > "$dest/sources.sha256"
git diff --no-index -- "$x/base/full/model/src/measure.rs" "$x/full/model/src/measure.rs" > "$dest/repair.diff" || test $? = 1
# Store duplicate recordings once without sharing inodes with a working copy.
python3 - "$dest" <<'PY'
from pathlib import Path
import hashlib,sys
root=Path(sys.argv[1])
seen={}
with (root/'SUMS').open('w') as sums:
    for p in sorted(root.rglob('*')):
        if not p.is_file() or p==root/'SUMS': continue
        data=p.read_bytes()
        sha=hashlib.sha256(data).hexdigest()
        if sha in seen and len(data)>4096:
            assert data==seen[sha].read_bytes()
            p.unlink()
            p.hardlink_to(seen[sha])
        seen[sha]=p
        print(sha,'',p.relative_to(root),file=sums)
PY
(cd "$dest" && sha256sum --quiet -c SUMS)
tar -C "$dest" -cJf "$x/receipts.tar.xz" .
sha256sum "$x/receipts.tar.xz"
