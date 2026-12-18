set -euo pipefail
(cd "$Q"; sha256sum --quiet -c SHA256SUMS)
K="$Q" bash "$Q/prepare.sh"
K="$Q" bash "$F/wire.sh"
cp "$N/tests.sh" "$W/kit/test.sh"
(cd "$W"; sha256sum --quiet -c "$Q/build.sha256")
bash "$Q/correction.sh"
(cd "$W"; sha256sum --quiet -c "$Q/corrected.sha256")
tar xf "$Q/inputs.tar.xz" -C "$W" fresh ready
(cd "$W"; grep -E '  (fresh|ready)/' "$Q/inputs.sha256" | sha256sum --quiet -c -)
cp "$Q"/{common.py,runner.sh,cross.py,trace.mjs} "$W/kit/"
