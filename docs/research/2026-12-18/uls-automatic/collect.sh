set -euo pipefail
cd "$W"
sha256sum --quiet -c "$K/live.sha256"
mkdir -p runlogs
cp ./*.log runlogs/
for l in py js ts java rs;do
    cp -r "sessions/$l/.git/lesscode/observations" "runlogs/$l"
done
find logs runlogs -type f | LC_ALL=C sort | xargs sha256sum > records.sha256
tar cJf "$K/records.tar.xz" logs runlogs records.sha256
sha256sum --quiet -c records.sha256
cp "$K/audit.py" kit/
