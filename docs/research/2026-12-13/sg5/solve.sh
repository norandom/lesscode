set -eu
export LD_LIBRARY_PATH=/trial/z3/usr/lib/x86_64-linux-gnu
z() { timeout 10 /trial/z3/usr/bin/z3 "$@"; }
z new.smt2 > clean.answer
cat clean.answer
for i in 1 2 3 4 5; do
    sed "/^(check-sat)/i (assert (= n $i))" fault.smt2 >"n$i.smt2"
    sed '/get-value/d' "n$i.smt2" | z -in >"n$i.answer"
    cat "n$i.answer"
    if grep -qx sat "n$i.answer";then z "n$i.smt2" >witness.txt; cat witness.txt; break;fi
done
for f in check-*.smt2;do z "$f";done >cells.txt
sort cells.txt|uniq -c
