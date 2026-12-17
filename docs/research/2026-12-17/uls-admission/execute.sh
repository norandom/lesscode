set -eu
stage(){ python3 -B /kit/run.py "$1"; }
stage build
for a in base equivalent fault name repair; do
  (cd arms/"$a" && timeout 60 /trial/tools/node /kit/bind.cjs) > runs/"$a".json
  stage parts-"$a"
  stage pair-"$a"
done
(cd arms/base && timeout 60 /trial/tools/node /kit/bind.cjs rebound) > runs/rebound.json
stage missing
cp -r arms/base arms/changed
printf '\n' >> arms/changed/dist/esm/uuid-bin.js
TRACE=/trial/runs/changed.events timeout 60 tools/node --import /kit/probe.mjs arms/changed/dist/esm/bin/uuid v5 example.com DNS > runs/changed.stdout
python3 -B /kit/check.py
