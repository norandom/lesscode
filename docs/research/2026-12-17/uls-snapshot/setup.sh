set -eu
K="$G" bash "$G/prepare.sh"
(cd "$W"; sha256sum --quiet -c "$G/inputs.sha256"
 tar xf "$L/uls-d/results.tar.xz" arms/base arms/equivalent runs/build/base.json runs/build/equivalent.json
 mv runs historical; mkdir earlier; tar xf "$E/results.tar.xz" -C earlier)
K="$E" bash "$E/wire.sh"
cp "$E"/{run.py,challenge.py,cases.py} "$W/kit/"
