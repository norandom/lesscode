#!/bin/bash
set -euo pipefail
d=${TRIAL:?set TRIAL}
day=docs/research/2026-12-14
git show "ad77935:$day/sg23/search.py" > "$d/sg23.py"
git show "ad77935:$day/sg23/trace.py" > "$d/sg23_trace.py"
cp "$d/sg23.py" "$d/search.py"
patch -s "$d/search.py" < "$day/sg26/search.patch"
cp "$day/sg25/observe.py" "$day/sg26/build_trace.py" "$d/"
(cd "$d" && sha256sum original.rs sg23.py sg23_trace.py search.py observe.py build_trace.py queue/src/main.rs > results/generator.sha256)
bash "$day/sg20/container.sh" bash -ec '
python3 build_trace.py
date -u -Is > results/search.start
python3 search.py
date -u -Is > results/search.end
sha256sum results/streams.jsonl > results/streams.sha256'
