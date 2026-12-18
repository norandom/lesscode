set -euo pipefail
cd "$W"
sha256sum --quiet -c "$K/review.sha256" "$K/live.sha256" "$K/routed.sha256"
mkdir -p runlogs
cp ./*.log runlogs/
cp kit/review.json runlogs/initial.json
cp routed/review.json runlogs/current.json
find logs runlogs -type f | LC_ALL=C sort | xargs sha256sum > records.sha256
tar cJf "$K/records.tar.xz" logs runlogs records.sha256
sha256sum --quiet -c records.sha256
cp "$K/audit.py" kit/
