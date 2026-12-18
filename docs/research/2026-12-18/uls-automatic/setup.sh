set -euo pipefail
for kit in "$O" "$I"; do (cd "$kit";sha256sum --quiet -c SHA256SUMS);done
K="$I" bash "$I/setup.sh"
K="$I" python3 "$I/wire.py"
K="$O" python3 "$O/wire.py"
K="$O" python3 "$O/prepare.py"
mkdir "$W/prior"
tar xf "$O/records.tar.xz" -C "$W/prior"
(cd "$W/prior";sha256sum --quiet -c records.sha256)
cp "$W/prior/runlogs/current.json" "$W/kit/review.json"
cp -r "$W/kit" "$W/routed"
python3 - <<'PY'
from pathlib import Path
import os,subprocess
i=Path(os.environ['I'])
s=(i/'prepare.py').read_text().split('pins={}')[0]
s=s.replace("kit=w/'kit'","kit=w/'routed'").split("put('trace.mjs'")[0]
subprocess.run(['python3','-c',s],env=dict(os.environ,K=str(i)),check=True)
PY
(cd "$W";sha256sum --quiet -c "$O/routed.sha256";grep ' kit/' "$O/review.sha256"|sha256sum --quiet -c -)
cp -p "$HOME/.cache/lesscode/uls-review-257-evidence/core" "$W/tools/previous"
(cd "$W";grep '  tools/core$' "$O/build.txt"|sed 's|tools/core|tools/previous|'|sha256sum --quiet -c -)
