set -euo pipefail
mkdir -p "$W"/{kit,cargo/registry,tools}
bash "$K/setup.sh"
trial() { K="$W/kit" bash "$P/run.sh" "$@"; }
trial python3 -B /kit/prepare.py > "$W/heads"
cmp "$W/heads" "$T/heads.txt"
bash "$K/adapt.sh"
(cd "$W"; sha256sum --quiet -c "$K/live.sha256")
tar xf "$K/records.tar.xz" -C "$W"
trial timeout 30 python3 -Bu /kit/audit.py
