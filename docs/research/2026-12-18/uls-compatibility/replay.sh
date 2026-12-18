set -euo pipefail
mkdir -p "$W"/{kit,cargo/registry}
for pair in "331 $Q" "332 $J" "333 $Z" "335 $V";do
  n=${pair%% *}
  kit=${pair#* }
  (cd "$kit";sha256sum --quiet -c SHA256SUMS)
  mkdir "$W/$n"
  tar xf "$kit/records.tar.xz" -C "$W/$n" logs
done
cp "$HOME/.cache/lesscode/uls-binding-251-evidence/core" "$W/old"
cp "$HOME/.cache/lesscode/uls-collection-253-evidence/core" "$W/new"
(cd "$W";for kit in "$Z" "$V";do grep '  tools/core$' "$kit/build.txt";done | sed '1s|tools/core|old|;2s|tools/core|new|' |sha256sum --quiet -c -)
cp "$K/matrix.py" "$W/kit/"
K="$W/kit" bash "$P/run.sh" timeout 120 python3 -Bu /kit/matrix.py
