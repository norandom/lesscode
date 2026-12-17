set -euo pipefail
sha256sum --quiet -c "$K/inputs.sha256"
(cd "$P" && sha256sum --quiet -c SHA256SUMS)
K="$P" bash "$P/setup.sh"
mkdir "$W/kit" "$W/prior"
tar xf "$P/records.tar.xz" -C "$W/prior"
cp "$P/test_choices.py" "$K"/{producer.py,verify_flow.py,binary.sha256} "$W/kit/"
for f in witness.py receiver.rs study.py; do
    patch -s "$P/$f" -o "$W/kit/$f" < "$K/$f.patch"
done
cp "$W/kit/receiver.rs" "$W/probe/src/main.rs"
cp "$K/reconcile.rs" "$W/probe/src/"
(cd "$W" && sha256sum --quiet -c "$K/assembled.sha256")
