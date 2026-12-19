set -euo pipefail
test ! -e "$W"
mkdir -p "$W"
date -Iseconds > "$W/start"
mkdir -p "$W"/{arms,cargo/registry,authority}
cp -a "$F/crossing"/{kit,tools} "$W/"
cp -a "$F/crossing/arms"/{base,caller,callee} "$W/arms"
cp -a "$F/crossing/authority/records" "$W/authority/"
(cd "$W";echo "f1716c33d0941d296868c5e412cd664888e10afd5acca8dc90950e21b84a6846  tools/core" |sha256sum --quiet -c -
tail -n +2 "$R/uls-crossing/inputs.sha256" |sha256sum --quiet -c -
find tools/node_modules -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum | sha256sum | cmp - "$R/uls-crossing/modules.sha256")
python3 -B "$Z/prepare.py"
offline(){ bash "$R/uls-receivers/run.sh" "$@"; }
offline python3 -Bu /kit/review.py > "$W/pin"
p=$(cat "$W/pin")
offline env LESSCODE_REVIEW_REVISION="$p" timeout 270 python3 -Bu /kit/cross.py > "$W/live.log"
offline python3 -Bu /kit/narrow.py > "$W/narrow.log"
cp "$D/diagnose.py" "$K"
offline env LESSCODE_REVIEW_REVISION="$p" python3 -Bu /kit/diagnose.py > "$W/diagnosis.log"
F="$W" PYTHONPATH="$H" python3 -B - <<'PY'
import os,pathlib,audit
audit.old=pathlib.Path(os.environ['V'])/'entry/prior'
audit.f=pathlib.Path(os.environ['W']).parent
audit.crossing()
PY
date -Iseconds > "$W/end"
