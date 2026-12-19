set -euo pipefail
deadline=$((SECONDS+2700))
for i in 1 2 3;do
  export SECONDS_LEFT=$((deadline-SECONDS))
  test "$SECONDS_LEFT" -gt 0
  if bash "$V/export355.sh";then exit 0;fi
  cp "$V/installed.log" "$V/failed-$i.log"
  test ! -d "$V/installed"
  grep -q 'failed to resolve image' "$V/installed.log"
  if grep -Eq 'test result:|Starting .*tests|Summary .*tests run' "$V/installed.log";then exit 1;fi
  if test "$i" -lt 3;then sleep 15;fi
done
exit 1
