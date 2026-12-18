#!/bin/bash
set -euo pipefail

repo=$(pwd)
R="$repo/docs/research/2026-12-17"
Y="$repo/docs/research/2026-12-18"
P="$R/uls-receivers" Q="$R/uls-unseen" J="$Y/uls-generated"
Z="$Y/uls-resolution" V="$Y/uls-collection" I="$Y/uls-invocation"
O="$Y/uls-review" RR="$Y/uls-recheck" AA="$Y/uls-automatic"
K="$Y/uls-readers"
W=/home/mc/.cache/lesscode/uls-wide-reader-323
export W
test ! -e "$W"
mkdir -p "$W"/kit "$W"/cargo/registry
for pair in "331 $Q" "332 $J" "333 $Z" "335 $V" "337 $I" "339 $O" "341 $AA"; do
  n=${pair%% *}; kit=${pair#* }
  (cd "$kit" && sha256sum --quiet -c SHA256SUMS)
  mkdir "$W/$n"
  tar xf "$kit/records.tar.xz" -C "$W/$n" logs
done
cp /home/mc/.cache/lesscode/uls-review-257-evidence/core "$W/old"
cp /home/mc/.cache/lesscode/uls-automatic-259-evidence/core "$W/new"
cp /home/mc/.cache/lesscode/uls-native-partial-overlay-318-evidence/core "$W/third"
(cd "$W"; for kit in "$O" "$AA"; do grep '  tools/core$' "$kit/build.txt"; done | sed '1s|tools/core|old|;2s|tools/core|new|' | sha256sum --quiet -c -)
echo '76e89badce3cfa7f25a251a21db476f2ff7ee58fa971af5e112401448dbd5cba  third' | (cd "$W" && sha256sum --quiet -c -)
(cd "$RR" && sha256sum --quiet -c SHA256SUMS)
cp "$RR/matrix.json" "$W/previous.json"
tar xf "$O/records.tar.xz" -C "$W/339" runlogs/current.json
cp "$W/339/runlogs/current.json" "$W/kit/review.json"
K="$K" W="$W" python3 "$Y/uls-wide-reader-replay/prepare.py"
K="$W/kit" bash "$P/run.sh" timeout 180 python3 -Bu /kit/matrix.py >"$Y/uls-wide-reader-replay/run.log" 2>&1
K="$K" W="$W" python3 "$Y/uls-wide-reader-replay/compare.py"
