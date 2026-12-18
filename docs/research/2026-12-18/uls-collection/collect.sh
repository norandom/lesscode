set -eu
cd "$W"
find logs -type f | LC_ALL=C sort | xargs sha256sum > records.sha256
tar cJf "$K/records.tar.xz" logs records.sha256
cp "$K/audit.py" kit/
sha256sum --quiet -c records.sha256
