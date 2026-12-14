#!/usr/bin/env bash
set -euo pipefail
if command -v python || command -v python3; then exit 1; fi
mkdir results
attempt() {
    local rc=0
    cp "$1.request" request.json
    timeout 180 ./invoke "results/$2" > "results/$2.log" 2>&1 || rc=$?
    cp selection.json "results/$2/selection"
    echo "$1 $2 exit $rc"
    test "$rc" = "$3"
    if [[ "$rc" == 0 ]]; then
        cmp selection.json "results/$2/end.json"
    else
        cmp selection.json "results/$2/start.json"
        test ! -e "results/$2/bundle"
    fi
}
attempt clean first 0
attempt clean selected 0
! cmp -s results/first/selection results/selected/selection || exit 1
attempt changed fault 1
grep -Fx 'refused JVM difference' results/fault.log
printf 'unsat\nunsat\nunsat\nsat\nsat\n' | cmp - results/fault/raw/difference.out
awk -F '\t' '{n=split($1,a,","); counts[n]++} END {exit !(NR==8 && counts[3]==1 && counts[4]==7)}' results/fault/differences
for arm in base changed; do
    java -cp "$arm/classes:io.jar" GuardReplay witness hasNext close next > "results/$arm.witness"
done
grep -F $'next\tthrows:NoSuchElementException\t1' results/base.witness
grep -F $'next\toak\t1' results/changed.witness
# Change a pinned source after compilation while preserving the original class.
parser=clean/java/org/apache/commons/csv/CSVParser.java
cp "$parser" saved.java
trap 'mv saved.java "$parser"' EXIT
echo '// stale' >> "$parser"
attempt clean stale 1
grep -F 'CSVParser.java: FAILED' results/stale.log
