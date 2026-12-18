#!/bin/bash
set -euo pipefail
: "${W:?new scratch}" "${BASE:?frozen pre-A}" "${AFTER:?frozen post-A}"
export W
R=$PWD/docs/research/2026-12-17
Y=$PWD/docs/research/2026-12-18
T=$Y/uls-group-a-readers
mkdir "$W"
mkdir -p "$W/kit" "$W/cargo/registry"
date -Iseconds > "$W/started"
cp "$BASE" "$W/old"
cp "$AFTER" "$W/new"
(cd "$W" && sha256sum old new > hashes)
awk '/SHA-256 [0-9a-f]+\.$/ {print substr($NF,1,64),++n==1 ? " old" : " new"}' "$T/protocol.md" | diff - "$W/hashes"
for pair in "331 $R/uls-unseen" "332 $Y/uls-generated" "333 $Y/uls-resolution" "335 $Y/uls-collection" "337 $Y/uls-invocation" "339 $Y/uls-review" "341 $Y/uls-automatic"
do
  n=${pair%% *}
  kit=${pair#* }
  (cd "$kit" && sha256sum --quiet -c SHA256SUMS)
  mkdir "$W/$n"
  tar xf "$kit/records.tar.xz" -C "$W/$n" logs
done
(cd "$Y/uls-readers" && sha256sum --quiet -c SHA256SUMS)
cp "$Y/uls-wide-reader-replay/matrix.json" "$W/research.json"
python3 -B "$T/compare.py" stage
K="$W/kit" bash "$R/uls-receivers/run.sh" timeout 180 python3 -Bu /kit/matrix.py > "$W/run.log" 2>&1
python3 -B "$T/compare.py" compare
date -Iseconds > "$W/ended"
du -sk "$W"
