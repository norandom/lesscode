set -euo pipefail
for kit in "$Q" "$Z" "$V" "$K"; do (cd "$kit";sha256sum --quiet -c SHA256SUMS);done
mkdir -p "$W"/{kit,cargo/registry,sealed,prior}
tar xf "$Q/inputs.tar.xz" -C "$W" fresh ready oracle
tar xf "$Z/frozen.tar.xz" -C "$W/sealed"
tar xf "$V/records.tar.xz" -C "$W/prior" logs
tar xf "$K/records.tar.xz" -C "$W"
cp "$Q/common.py" "$K"/{audit,python_fix}.py "$W/kit/"
(cd "$W";sha256sum --quiet -c "$Q/inputs.sha256" records.sha256)
(cd "$W/sealed";grep '  logs/' "$Z/frozen.sha256"|sha256sum --quiet -c -)
K="$W/kit" bash "$P/run.sh" timeout 90 python3 -Bu /kit/audit.py
