set -euo pipefail
sha256sum --quiet -c "$K/inputs.sha256"
(cd "$A" && sha256sum --quiet -c SHA256SUMS)
K="$A" bash "$A/prepare.sh"
mkdir -p "$W"/{prior,kit}
tar xf "$A/records.tar.xz" -C "$W/prior"
cp "$A"/{fixtures,study,cursor}.py "$W/kit/"
cp docs/research/2026-12-16/uls-{b/observe.py,c/runner.sh} "$W/kit/"
cp "$A/heads.txt" "$W/prior/"
cp "$K"/{cases,run}.py "$W/kit/"
