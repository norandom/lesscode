set -euo pipefail
for kit in "$Q" "$I" "$K";do (cd "$kit";sha256sum --quiet -c SHA256SUMS);done
mkdir -p "$W"/{kit,cargo/registry,prev}
tar xf "$I/records.tar.xz" -C "$W/prev" logs
tar xf "$K/records.tar.xz" -C "$W"
cp "$Q/common.py" "$K"/{audit.py,variants.py,roots.json} "$W/kit/"
(cd "$W";sha256sum --quiet -c records.sha256)
K="$W/kit" bash "$P/run.sh" timeout 90 python3 -Bu /kit/audit.py
