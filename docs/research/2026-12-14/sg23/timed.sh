#!/bin/bash
set -euo pipefail
d=${TRIAL:?set TRIAL}
day=docs/research/2026-12-14
mkdir -p "$d/timed/results/queries" "$d/timed/queue/target/debug" "$d/timed/z3/usr/bin"
for f in clean-trace training-trace search.py queue/target/debug/sg20-hybrid z3/usr/bin/z3; do
    cp "$d/$f" "$d/timed/$f"
done
cp "$day/sg23/timed.py" "$d/timed/"
TRIAL="$d/timed" bash "$day/sg20/container.sh" python3 timed.py
cmp "$d/results/streams.jsonl" "$d/timed/results/streams.jsonl"
diff -qr "$d/results/queries" "$d/timed/results/queries"
