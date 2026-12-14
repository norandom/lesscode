#!/bin/bash
set -euo pipefail
day=docs/research/2026-12-14
d=${TRIAL:?set TRIAL}
cp "$day/sg23"/{trace.py,search.py,protocol.md} "$d/"
(cd "$d" && sha256sum trace.py search.py protocol.md original.rs queue/src/main.rs > results/generator.sha256)
bash "$day/sg20/container.sh" bash -ec '
python3 trace.py
date -u -Is > results/search.start
python3 search.py
date -u -Is > results/search.end
sha256sum results/streams.jsonl > results/streams.sha256'
