set -euo pipefail
(cd "$A";sha256sum --quiet -c SHA256SUMS)
cd "$V"
date -Iseconds >start355
mkdir previous354
mv new-js new-py package migration *.log candidate.sha256 evaluated352 budget-*.json* previous354/
tar xf "$A/trial-delta.tar.xz"
sed -n '/^for l in py js/,/^done/p' "$J/stage.sh" | sed 's/first.ledger/equivalent.ledger/' | bash -eu
python3 -B "$B/stage.py"
sed 's/oracle.json,py.bundle,js.bundle/oracle.json,py.bundle,js.bundle,vectors.json/' "$A/verify.sh" > verify355.sh
sed 's/oracle.json,py.bundle,js.bundle/oracle.json,py.bundle,js.bundle,vectors.json/;s/timeout 2700/timeout "$SECONDS_LEFT"/;s/mkdir "\$V\/package"/mkdir -p "$V\/package"/' "$A/export.sh" >export355.sh
