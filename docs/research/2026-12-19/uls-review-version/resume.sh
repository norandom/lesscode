set -euo pipefail
h=$V/new-$1
grep -q 'FileNotFoundError: .*first.ledger' "$h/execution.log"
mv "$h/execution.log" "$h/initial.log"
sed -i "/ledger.write_bytes(row or /s/first.ledger/equivalent.ledger/" "$h/readers.py"
cp "$J/resume.py" "$h/run.py"
bash "$J/worker.sh" "$1"
