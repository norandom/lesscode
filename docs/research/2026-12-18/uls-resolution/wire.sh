set -eu
K="$J" bash "$J/wire.sh"
(cd "$W"; sha256sum --quiet -c "$J/build.sha256")
uv run --offline --no-project --python /usr/bin/python3 "$K/wire.py"
