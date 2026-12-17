set -eu
s=$P/../uls-snapshot
for d in "$s" "$E" "$G" "$L/uls-a" "$L/uls-b" "$L/uls-c" "$L/uls-d"; do (cd "$d"; sha256sum --quiet -c SHA256SUMS); done
K="$s" bash "$s/setup.sh"
K="$W/kit" bash "$P/run.sh" sh /kit/resolve.sh
xzcat "$s/review.diff.xz" | patch -s -p1 -d "$W/source"
cd "$W"
sha256sum --quiet -c "$s/build-inputs.sha256"
mkdir slices
cd slices
tar xf "$L/uls-b/sources.tar.xz"
tar xf "$L/uls-c/inputs.tar.xz"
sha256sum --quiet -c "$L/uls-c/inputs.sha256"
