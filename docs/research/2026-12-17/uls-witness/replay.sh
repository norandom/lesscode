set -eu
cd "$W"
mkdir -p kit cargo/registry
tar xf "$K/records.tar.xz"
cp "$K"/*.py "$K/watch.mjs" kit/
cp kit/compiled.py kit/initial.py
sed -i "s/cmd.replace('--lib --test smoke'/cmd.replace('--no-fail-fast --lib --test smoke'/" kit/compiled.py
sha256sum --quiet -c "$K/corrected.sha256"
K="$W/kit" bash "$P/run.sh" timeout 45 python3 -Bu /kit/audit.py
