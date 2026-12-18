set -euo pipefail
mkdir -p "$W"/{kit,cargo/registry}
n=331
for kit in "$Q" "$J" "$Z"; do
  (cd "$kit"; sha256sum --quiet -c SHA256SUMS)
  mkdir "$W/$n"
  tar xf "$kit/records.tar.xz" -C "$W/$n" logs
  n=$((n+1))
done
cp "$K/history.py" "$W/kit/"
K="$W/kit" bash "$P/run.sh" timeout 60 python3 -Bu /kit/history.py
