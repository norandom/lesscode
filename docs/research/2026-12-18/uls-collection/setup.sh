set -euo pipefail
for kit in "$Q" "$J" "$Z" "$U"; do (cd "$kit";sha256sum --quiet -c SHA256SUMS);done
bash "$J/setup.sh"
bash "$U/tools.sh"
K="$Z" bash "$Z/wire.sh"
(cd "$W";sha256sum --quiet -c "$Z/build.sha256" "$U/nextest.sha256")
mkdir "$W/sealed"
tar xf "$Z/frozen.tar.xz" -C "$W/sealed"
(cd "$W/sealed";grep '  logs/' "$Z/frozen.sha256"|sha256sum --quiet -c -)
tar xf "$Q/inputs.tar.xz" -C "$W" oracle
(cd "$W";sha256sum --quiet -c "$Q/inputs.sha256")
cp "$Q/compare.py" "$J/measure.py" "$Z/controls.py" "$W/kit/"
