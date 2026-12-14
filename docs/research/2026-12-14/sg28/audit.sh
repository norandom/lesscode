#!/bin/bash
set -euo pipefail
export PATH=/trial:/trial/bin:$PATH
spec=.kiro/specs/streams
git clone -q --no-local src fresh
git -C fresh config user.name Codex
git -C fresh config user.email codex@localhost
if core step guard --repo fresh --branch step/streams --revision HEAD > results/no-local-base.guard 2>&1; then exit 1; fi
grep -q "main is not a commit" results/no-local-base.guard
git -C fresh branch main origin/main
core step guard --repo fresh --branch step/streams --revision HEAD > results/fresh.guard
echo '// After the recorded revision.' >> fresh/src/stream_monitor.rs
git -C fresh commit -qam 'stale verdict control'
status=0
core step guard --repo fresh --branch step/streams --revision HEAD > results/stale.guard 2>&1 || status=$?
test "$status" = 1
cp "src/$spec/evidence.json" results/candidate.evidence.json
cp src/.kiro/steps/ledger.jsonl results/ledger.jsonl
cp source-pins.json results/
python3 - <<'PY'
import json
from pathlib import Path
p=Path("results")
def read(name): return json.loads((p/name).read_text())
assert not read("plan.json")["incomplete"]
v=read("candidate.verdict.json")
assert v["result"]=="accepted" and read("adverse.verdict.json")["result"]=="refused"
assert all(t["result"]=="pass" for t in v["checks"])
assert v["size"]["tokens"][0] > v["size"]["tokens"][1]
assert (p/"record.exit").read_text().strip() == (p/"guard.exit").read_text().strip() == "0"
assert read("ledger.jsonl")["revision"]==v["revision"]==read("candidate.evidence.json")["revision"]
assert read("candidate.evidence.json")["criteria"][0]["passed"]
assert read("candidate-proof/evidence.json")["differences"]==0 and read("adverse-proof/evidence.json")["differences"]>0
assert read("baseline.metrics")["edges"] == read("candidate.metrics")["edges"]
PY
