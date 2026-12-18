set -eu
cd "$W"
sha256sum --quiet -c "$K/live.sha256"
K="$W/kit" bash "$P/run.sh" bash -c '
target() {
  python3 -Bu /kit/live.py "$1" >"$1.log" 2>&1
  echo "$1 $?"
  date -u
}
( target java; target ts ) &
a=$!
( target js; target py; target rs ) &
b=$!
wait "$a" "$b"
'
