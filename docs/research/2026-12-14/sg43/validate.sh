#!/usr/bin/env bash
set -euo pipefail
arm=$1
dest=$2
raw="$dest/raw"
cmp "$arm.plan" "$raw/plan"
sha256sum --quiet -c "$raw/plan"
cmp words "$raw/words"
cmp base.smt2 "$raw/base.smt2"
cmp "$arm.smt2" "$raw/step.smt2"
cmp "$arm.diff.smt2" "$raw/difference.smt2"
cmp "$arm.receipt" "$raw/receipt.json"
cmp "$arm.verdict" "$raw/verdict.json"
for item in base step difference; do
    ./z3 -T:60 "$raw/$item.smt2" > "$dest/$item.repeat"
    cmp "$dest/$item.repeat" "$raw/$item.out"
done
replay() {
    java -cp "$1/classes:io.jar" GuardReplay all > "$dest/$2.repeat.tsv"
    cmp "$dest/$2.repeat.tsv" "$raw/$2.tsv"
    awk -f trace.awk words "$raw/$2.tsv" > "$dest/$2.actual"
    cmp "$dest/$2.actual" "$raw/$2.out"
}
replay base base
replay "$arm" step
paste words "$dest/base.actual" "$dest/step.actual" | awk '$2 != $3' > "$dest/differences"
if ! cmp -s "$raw/base.tsv" "$raw/step.tsv"; then
    echo 'refused JVM difference'
    exit 1
fi
printf 'unsat\n%.0s' {1..5} | cmp - "$raw/difference.out"
