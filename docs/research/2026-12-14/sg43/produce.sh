#!/usr/bin/env bash
set -euo pipefail
arm=$1
raw="$2/raw"
mkdir "$raw"
cp "$arm.plan" "$raw/plan"
cp words "$raw/"
cp base.smt2 "$raw/"
cp "$arm.smt2" "$raw/step.smt2"
cp "$arm.diff.smt2" "$raw/difference.smt2"
java -cp base/classes:io.jar GuardReplay all > "$raw/base.tsv"
java -cp "$arm/classes:io.jar" GuardReplay all > "$raw/step.tsv"
for item in base step difference; do
    ./z3 -T:60 "$raw/$item.smt2" > "$raw/$item.out"
done
cp "$arm.receipt" "$raw/receipt.json"
cp "$arm.verdict" "$raw/verdict.json"
