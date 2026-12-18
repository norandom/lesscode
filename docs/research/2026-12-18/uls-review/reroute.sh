set -euo pipefail
python3 "$K/routing.py"
cd "$W"
sha256sum routed/observe.py routed/review.json > "$K/routed.sha256"
K="$W/routed" bash "$P/run.sh" bash -c '
target() {
  python3 -Bu /kit/session.py "$1" >"$1.log" 2>&1
  echo "$1 $?"
  date -u
}
( target java; target ts ) &
a=$!
( target js; target rs ) &
b=$!
wait "$a" "$b"
'
