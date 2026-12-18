set -euo pipefail
for kit in "$Q" "$O" "$K";do (cd "$kit";sha256sum --quiet -c SHA256SUMS);done
mkdir -p "$W"/{kit,cargo/registry,prior}
tar xf "$O/records.tar.xz" -C "$W/prior"
tar xf "$K/records.tar.xz" -C "$W"
cp "$Q/common.py" "$K/audit.py" "$W/kit/"
(cd "$W";sha256sum --quiet -c records.sha256)
(cd "$W/prior";sha256sum --quiet -c records.sha256)
K="$W/kit" bash "$P/run.sh" timeout 90 python3 -Bu /kit/audit.py
