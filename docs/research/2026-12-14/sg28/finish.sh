#!/bin/bash
set -euo pipefail
export PATH=/trial:/trial/bin:$PATH
export CARGO_NET_OFFLINE=true
cd /trial/src
clean=$(git rev-parse HEAD)
# A dedicated wrong-direction commit and a repair reproduce the criterion on both sources.
sed -i 's/\.1.push_str(\&event.payload)/.1.insert_str(0, \&event.payload)/' src/stream_monitor.rs
git commit -qam 'adverse control: prepend the candidate chunks'
python3 - "$clean" <<'PY'
import hashlib,json,subprocess,sys
from pathlib import Path
def digest(b): return hashlib.sha256(b).hexdigest()
Path("/trial/source-pins.json").write_text(json.dumps(dict(
    candidate=digest(subprocess.check_output(["git","show",sys.argv[1]+":src/stream_monitor.rs"])),
    adverse=digest(Path("src/stream_monitor.rs").read_bytes()),
    baseline_binary=digest(Path("/trial/original").read_bytes()))))
PY
spec=.kiro/specs/streams
for arm in adverse candidate; do
    if [[ $arm = candidate ]]; then
        git restore --source="$clean" -- src/stream_monitor.rs
        git commit -qam 'restore forward accumulation'
    fi
    git rev-parse HEAD > "/trial/results/$arm.revision"
    status=0
    python3 /trial/criterion.py > "/trial/results/$arm.criterion-log" 2>&1 || status=$?
    if [[ $arm = adverse ]]; then test "$status" = 1 && test -s /trial/results/adverse-proof/evidence.json; else test "$status" = 0; fi
    status=0
    timeout 900 core step check --repo /trial/src --declaration "$spec/step.json" --work "/trial/check-$arm" > "/trial/results/$arm.check" 2>&1 || status=$?
    echo "$status" > "/trial/results/$arm.exit"
    cp "$spec/verdict.json" "/trial/results/$arm.verdict.json"
    if [[ "$arm" = adverse ]]; then test "$status" != 0; fi
done
status=0
core step record --repo /trial/src --declaration "$spec/step.json" > /trial/results/record.log 2>&1 || status=$?
echo "$status" > /trial/results/record.exit
if test "$status" = 0; then git add "$spec" .kiro/steps/ledger.jsonl; git commit -qm record; fi
status=0
core step guard --repo /trial/src --branch step/streams --revision HEAD > /trial/results/guard.log 2>&1 || status=$?
echo "$status" > /trial/results/guard.exit
