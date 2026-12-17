set -eu
bash "$H/prepare-audit.sh"
cd "$W"
cp "$K/audit.py" kit/
cp source/native/src/contracts.json logs/
cp frozen/base/LICENSE.md licenses/launcher.md
for key in first stale substitution second; do
    mkdir -p "logs/publication/$key"
    cp "publication/$key/"{step,base}-run.json "logs/publication/$key/"
done
