#!/usr/bin/env bash
set -euo pipefail
day=docs/research/2026-12-14
s=$day/sg43
today=docs/research/2026-12-15
d=${TRIAL:?}
a=$d/java
r=$d/planning
cp "$today/sg47/probes.sh" "$today/sg48/controls.sh" "$d/"
cp "$today/sg48/csv.json" "$r/"
bash "$day/sg20/container.sh" bash controls.sh > "$r/controls.log" 2>&1
# Compile and run the changed Java source without a solver comparison.
bash "$s/jvm.sh" bash -ec '
cd unsupported
javac -proc:none -encoding UTF-8 -cp ../io.jar -d classes src/main/java/org/apache/commons/csv/*.java GuardReplay.java
java -cp classes:../io.jar GuardReplay all > ordinary.tsv 2> extra.log
grep -Fxq next extra.log'
cp "$a/unsupported/"{ordinary.tsv,extra.log} "$r/"
cp "$s/compile.sh" "$a/build.sh"
bash "$s/jvm.sh" bash build.sh > "$a/build.log" 2>&1
cp "$s/model.rs" "$a/"
bash "$day/sg20/container.sh" bash -c 'cd java && rustc --edition 2021 model.rs -o model && ./model'
cp "$s"/{produce.sh,request.sh,validate.sh,cases.sh,trace.awk,positive.sh} "$a/"
bash "$s/jvm.sh" bash -c 'bash request.sh && bash cases.sh && bash positive.sh' > "$a/cases.log" 2>&1
cmp "$r/ordinary.tsv" "$a/results/first/raw/base.tsv"
bash "$s/collect.sh" > "$r/audit.log" 2>&1
date -u
