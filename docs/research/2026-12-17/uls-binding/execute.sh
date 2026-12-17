set -euo pipefail
(cd "$W" && sha256sum --quiet -c "$K/frozen.sha256")
date -u
bash "$K/run.sh" timeout 180 python3 -u /kit/study.py live
date -u
