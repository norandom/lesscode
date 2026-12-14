set -eu
cd /trial
for layout in original renamed private;do
 date -u
 rc=0
 bash cases.sh "$layout" >"$layout.log" 2>&1 || rc=$?
 echo "$layout $rc"
 tail -4 "$layout.log"
done
date -u
