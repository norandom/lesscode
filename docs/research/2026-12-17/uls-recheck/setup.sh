set -euo pipefail
(cd "$T" && sha256sum --quiet -c SHA256SUMS)
K="$T" bash "$T/setup.sh"
cp "$T"/{audit.py,live.py} "$W/kit/"
K="$T" bash "$T/adapt.sh"
cp "$HOME/.cache/lesscode/uls-selection-234-evidence/core" "$W/tools/"
(cd "$W"; grep '  tools/core$' "$T/frozen.sha256" | sha256sum -c -)
bash "$P/packages.sh"
