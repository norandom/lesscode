#!/usr/bin/env bash
set -euo pipefail
python3 -B reply.py request
for name in first selected; do
    date -u -Is
    verifier/target/debug/invoke "results/sg39/$name"
    cmp selection.json "results/sg39/$name/end.json"
    date -u -Is
done
python3 -B challenge.py cases > results/sg39/cases.log 2>&1
