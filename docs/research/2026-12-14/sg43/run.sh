#!/usr/bin/env bash
# From the project root using the SG42 directory before its cleanup.
set -euo pipefail
day=docs/research/2026-12-14
s="$day/sg43"
a=${TRIAL:?}/java
bash "$s/setup.sh"
cp "$s/compile.sh" "$a/build.sh"
bash "$s/jvm.sh" bash build.sh > "$a/build.log" 2>&1
cp "$s/model.rs" "$a/"
bash "$day/sg20/container.sh" bash -c 'cd java && rustc --edition 2021 model.rs -o model && ./model'
cp "$s"/{produce.sh,request.sh,validate.sh,cases.sh,trace.awk,positive.sh} "$a/"
bash "$s/jvm.sh" bash -c 'bash request.sh && bash cases.sh && bash positive.sh' > "$a/cases.log" 2>&1
bash "$s/collect.sh"
