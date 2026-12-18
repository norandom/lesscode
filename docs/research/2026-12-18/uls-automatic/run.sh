set -euo pipefail
cp "$K/live.py" "$W/kit/"
cp "$K/live.py" "$W/routed/"
cd "$W"
sha256sum --quiet -c "$O/routed.sha256"
grep ' kit/' "$O/review.sha256"|sha256sum --quiet -c -
sha256sum tools/core {kit,routed}/{live.py,review.json,actions.py,observe.py,trace.mjs,runner.sh,measure.py,common.py,controls.py} > "$K/live.sha256"
K="$W/routed" bash "$P/run.sh" bash -c '
target() {
  python3 -Bu /kit/live.py "$1" >"$1.log" 2>&1
  echo "$1 $?"
  date -u
}
( target java; target ts ) &
a=$!
( target js; target rs ) &
b=$!
wait "$a" "$b"
'
K="$W/kit" bash "$P/run.sh" python3 -Bu /kit/live.py py >py.log 2>&1
date -u
