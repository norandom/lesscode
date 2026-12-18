set -eu
cd "$W"
sha256sum --quiet -c "$K/live.sha256"
sha256sum --quiet -c "$K/correction.sha256"
cp corrected/review.json review.json
find logs -type f | LC_ALL=C sort | xargs sha256sum > records.sha256
sha256sum review.json >> records.sha256
tar cJf "$K/records.tar.xz" logs records.sha256 review.json
cp "$K"/{audit,python_fix}.py kit/
sha256sum --quiet -c records.sha256
