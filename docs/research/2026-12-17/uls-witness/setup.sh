set -eu
cd "$W"
mkdir -p kit cargo/registry tools
for d in "$L"/uls-{a,b,c} "$U" "$P/../uls-recheck"; do (cd "$d"; sha256sum --quiet -c SHA256SUMS); done
tar xf "$L/uls-a/inputs.tar.xz"
tar xf "$L/uls-b/sources.tar.xz"
tar xf "$L/uls-c/inputs.tar.xz"
sha256sum --quiet -c "$L/uls-c/inputs.sha256"
bash "$U/tools.sh"
sha256sum --quiet -c "$U/nextest.sha256"
tar xf "$P/../uls-recheck/records.tar.xz" records/fresh.bundle records/fresh.selection records/fresh/evidence.json
mv records r321
git clone -q r321/fresh.bundle r321/clone -b main
