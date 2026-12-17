set -eu
(cd "$W"; sha256sum --quiet -c "$N/build.sha256")
python3 "$K/freeze.py"
cp "$K/locals.rs" "$W/source/native/src/"
python3 "$K/place.py"
