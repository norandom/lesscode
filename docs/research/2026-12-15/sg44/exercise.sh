#!/usr/bin/env bash
set -euo pipefail
day=docs/research/2026-12-14
s=docs/research/2026-12-15/sg44
d=${TRIAL:?}
e=$d/results/sg44
cp "$s/exercise.py" "$d/"
for name in archived fresh; do
    if [[ $name == archived ]]; then
        rust=$day/sg42/receipts.tar.xz
        java=$day/sg43/receipts.tar.xz
    else
        rust=$d/sg42.tar.xz
        java=$d/sg43.tar.xz
    fi
    mkdir -p "$d/$name/csv"
    tar xf "$rust" -C "$d/$name"
    tar xf "$java" -C "$d/$name/csv"
    (cd "$d/$name" && sha256sum --quiet -c SUMS && cd csv && sha256sum --quiet -c SUMS)
    bash "$day/sg20/container.sh" python3 -B exercise.py "$name" > "$e/$name.log" 2>&1
done
mkdir -p "$d/recheck/results" "$d/recheck/calendar"
ln -s ../../archived/sg39 "$d/recheck/results/sg39"
ln -s ../../calendar/sg39 "$d/recheck/calendar/sg39"
sed -e 's|^root = Path("/trial")|root = Path("/trial/recheck")|' -e 's@root / "verifier/target/debug/lifecycle"@Path("/trial/verifier/target/debug/verify")@' "$day/sg41/matrix.py" > "$d/matrix44.py"
sed -e 's@^cd /trial$@cd /trial/recheck@;s@^src=/trial/@src=/trial/recheck/@' -e 's@/trial/recheck/verifier/target/debug/lifecycle@/trial/verifier/target/debug/verify@g' "$day/sg41/calendar.sh" > "$d/calendar44.sh"
bash "$day/sg20/container.sh" bash -ec '
export CONTRACT=/trial/results/sg44/archived/reply.json
CONTRACT_SHA=$(sha256sum "$CONTRACT" | cut -d" " -f1)
export CONTRACT_SHA
python3 -B matrix44.py
bash calendar44.sh' > "$e/regression.log" 2>&1
