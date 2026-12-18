set -euo pipefail
mkdir -p "$W"/{kit,cargo/registry,sealed}
tar xf "$Q/inputs.tar.xz" -C "$W"
tar xf "$K/records.tar.xz" -C "$W"
tar xf "$K/frozen.tar.xz" -C "$W/sealed"
cp "$Q"/{common,compare}.py "$W/kit/"
bash "$K/drivers.sh"
bash "$K/auditor.sh"
cd "$W"
sha256sum --quiet -c "$Q/inputs.sha256" records.sha256
cmp sealed/frozen.sha256 "$K/frozen.sha256"
grep '  tools/core$' "$K/frozen.sha256" | grep -Fxq "$(grep '  tools/core$' "$K/build.txt")"
grep -v '  tools/core$' "$K/frozen.sha256" | sha256sum --quiet -c -
(cd sealed; grep '  logs/' frozen.sha256 | sha256sum --quiet -c -)
K="$W/kit" bash "$P/run.sh" timeout 40 python3 -Bu /kit/audit.py
