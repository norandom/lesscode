set -eu
for d in "$T" "$D" "$X" "$F" "$U" "$P/../uls-recheck"; do (cd "$d"; sha256sum --quiet -c SHA256SUMS); done
patch -s -p1 -d "$W/source" < "$D/native.patch"
patch -s -p1 -d "$W/source" < "$T/selection.patch"
cd "$W"
mkdir -p previous logs
tar xf "$X/records.tar.xz" -C previous --wildcards 'records/js/original/receipt'
tar xf "$P/../uls-recheck/records.tar.xz" -C previous records/fresh.bundle records/fresh.selection
cp "$L/uls-c/runner.sh" kit/
{ echo "runner = open('/kit/runner.sh').read()"; sed -n '/^def script(/,/^    return src/p' "$U/compare.py"; } > kit/filters.py
