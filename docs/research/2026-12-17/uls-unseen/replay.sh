set -eu
mkdir -p "$W"/{kit,cargo/registry}
tar xf "$K/inputs.tar.xz" -C "$W"
tar xf "$K/records.tar.xz" -C "$W"
(cd "$W"; sha256sum --quiet -c "$K/inputs.sha256" records.sha256)
cp "$K"/{audit,common,compare}.py "$W/kit/"
K="$W/kit" bash "$P/run.sh" timeout 40 python3 -Bu /kit/audit.py
