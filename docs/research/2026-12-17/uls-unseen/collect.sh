set -euo pipefail
cd "$W"
cp frozen/base/LICENSE.md logs/cross/
cp frozen/base/{package.json,tsconfig.esm.json} logs/cross/
for lang in js rs py ts java; do
    mkdir "logs/$lang/first-run"
    cp jobs/"$lang"/badcheck/step-run/*.log "logs/$lang/first-run/"
done
find logs -type f -print0 | sort -z | xargs -0 sha256sum > records.sha256
sha256sum *.txt >> records.sha256
tar cJf "$K/records.tar.xz" records.sha256 logs *.txt
