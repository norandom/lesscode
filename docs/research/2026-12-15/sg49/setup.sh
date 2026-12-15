#!/usr/bin/env bash
# From the project root using a new TRIAL under ~/.cache/lesscode.
set -euo pipefail
s=docs/research/2026-12-15
d=${TRIAL:?}
bash "$s/sg47/setup.sh"
bash "$s/sg47/build.sh"
w=$d/sg46
mkdir "$w/edits" "$d/oracle"
mv "$w"/{reply,step.json,plan.json,config.json,specimen.bundle} "$d/oracle/"
echo "3d23e83b5e6b23b86b75a705bd3fe4cb1173da11199b03117df39be8bf1797cf  $w/schedule" | sha256sum -c -
git -C "$d/oracle/reply" bundle create "$w/main.bundle" main
for rev in db09747 f043691 0b4af29; do
    git -C "$d/oracle/reply" show "$rev:src/repair.rs" > "$w/edits/$rev.rs"
    git -C "$d/oracle/reply" rev-parse "$rev" "$rev:src" "$rev:tests" > "$w/edits/$rev.ids"
done
git -C "$d/oracle/reply" show 523fef3:tests/repair.rs > "$w/edits/regression.rs"
git clone -q -b main "$w/main.bundle" "$w/reply"
git -C "$w/reply" config user.name Study
git -C "$w/reply" config user.email study@localhost
test "$(git -C "$w/reply" rev-list --all --count)" = 1
cp "$s/sg47/probes.sh" "$w/"
sed 's|git show 523fef3:tests/repair.rs|cat /trial/edits/regression.rs|; /python3 -B \/trial\/replay47.py controls/d' "$s/sg47/controls.sh" > "$w/controls.sh"
TRIAL="$w" bash docs/research/2026-12-14/sg20/container.sh bash controls.sh > "$w/results/controls.log" 2>&1
git clone -q -b main "$w/reply" "$w/selection"
