set -euo pipefail
cp "$K/session.py" "$W/kit/"
cd "$W"
sha256sum --quiet -c "$K/review.sha256"
python3 - <<'PY'
from pathlib import Path
import json
pins=[json.loads(p.read_bytes()) for p in sorted(Path('logs').glob('*/review.json'))]
assert len(pins)==5
Path('kit/review.json').write_text(json.dumps({r['doc']['language']:r for r in pins},sort_keys=True)+'\n')
PY
sha256sum kit/session.py kit/review.json > "$K/live.sha256"
K="$W/kit" bash "$P/run.sh" bash -c '
target() {
  python3 -Bu /kit/session.py "$1" >"$1.log" 2>&1
  echo "$1 $?"
  date -u
}
( target java; target ts ) &
a=$!
( target js; target py; target rs ) &
b=$!
wait "$a" "$b"
'
