set -euo pipefail
cd "$W"
sha256sum --quiet -c frozen.sha256 "$J/drivers.sha256" "$K/scripts.sha256"
cp frozen/base/{LICENSE.md,package.json,tsconfig.esm.json} logs/cross/
for lang in java js rs py ts; do
    mkdir "logs/$lang/first-run"
    cp jobs/"$lang"/badcheck/step-run/*.log "logs/$lang/first-run/"
done
find logs -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > records.sha256
sha256sum *.log >> records.sha256
tar cJf "$K/records.tar.xz" records.sha256 logs *.log
bash "$K/auditor.sh"
