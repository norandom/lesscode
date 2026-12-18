set -euo pipefail
mkdir -p "$W"/{kit,cargo/registry}
for pair in "331 $Q" "332 $J" "333 $Z" "335 $V" "337 $I" "339 $O" "341 $AA";do
  n=${pair%% *}
  kit=${pair#* }
  (cd "$kit";sha256sum --quiet -c SHA256SUMS)
  mkdir "$W/$n"
  tar xf "$kit/records.tar.xz" -C "$W/$n" logs
done
cp "$HOME/.cache/lesscode/uls-review-257-evidence/core" "$W/old"
cp "$HOME/.cache/lesscode/uls-automatic-259-evidence/core" "$W/new"
(cd "$W";for kit in "$O" "$AA";do grep '  tools/core$' "$kit/build.txt";done | sed '1s|tools/core|old|;2s|tools/core|new|' |sha256sum --quiet -c -)
(cd "$RR" && sha256sum --quiet -c SHA256SUMS)
cp "$RR/matrix.json" "$W/previous.json"
mkdir "$W/changed" "$W/missing"
cp "$K/policy.py" "$W/changed/"
cp "$K/policy.py" "$W/missing/"
tar xf "$O/records.tar.xz" -C "$W/339" runlogs/current.json
cp "$W/339/runlogs/current.json" "$W/kit/review.json"
python3 - <<'PY'
from pathlib import Path
import hashlib,json,os
w=Path(os.environ['W'])
data=json.loads((w/'kit/review.json').read_bytes())
for pin in data.values():
    p=pin['doc']['observation_v1']
    del p['reviewed']
    pin['doc']['max_token_growth']-=1
    p['reviewed']=hashlib.sha256(json.dumps(pin,sort_keys=True).encode()).hexdigest()
(w/'changed/review.json').write_text(json.dumps(data,sort_keys=True)+'\n')
PY
cp "$K/matrix.py" "$W/kit/"
K="$W/kit" bash "$P/run.sh" timeout 180 python3 -Bu /kit/matrix.py
for mode in changed missing;do
  K="$W/$mode" bash "$P/run.sh" timeout 30 python3 -Bu /kit/policy.py "$mode"
done
