set -eu
mkdir -p "$W"/{kit,cargo/registry}
tar xf "$K/records.tar.xz" -C "$W"
cp "$W/logs/"{runner.sh,filters.py} "$K/audit.py" "$N/common.py" "$W/kit/"
cmp "$K/contracts.json" "$W/logs/contracts.json"
K="$W/kit" bash "$P/run.sh" timeout 40 python3 -Bu /kit/audit.py
