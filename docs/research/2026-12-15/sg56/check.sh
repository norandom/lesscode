#!/usr/bin/env bash
# Inside SG20 on the disposable branch only.
set -euo pipefail
cd /trial/repo
case=$1
expected=$2
dest="/trial/a/$case"
mkdir "$dest"
git rev-parse HEAD HEAD:src HEAD:tests > "$dest/ids"
date -u +%FT%TZ > "$dest/start"
rc=0
timeout 600 /trial/gate check "$case" > "$dest/command.log" 2>&1 || rc=$?
date -u +%FT%TZ > "$dest/end"
echo "$rc" > "$dest/status"
test "$rc" = "$expected"
for file in verdict.json evidence.json; do
    if test -f ".kiro/specs/thresholds/$file"; then cp ".kiro/specs/thresholds/$file" "$dest/"; fi
done
python3 - "$case" <<'PY'
import json,sys,pathlib
case=sys.argv[1]
a=pathlib.Path('/trial/a')/case
d=json.loads((a/'verdict.json').read_text())
print(case,d['revision'],d['size'],d['result'],[(x['name'],x['result']) for x in d['checks']])
assert d['revision']==(a/'ids').read_text().splitlines()[0]
if case=='missed':
    assert all(x['result']=='pass' for x in d['checks'][:-2])
    planted=d['checks'][-2]
    assert planted['name']=='planted faults' and planted['result']=='refused'
    assert 'swap:<=-><' in planted['detail']
else:
    assert all(x['result']=='pass' for x in d['checks'][:-1])
receipt=pathlib.Path('/trial/out')/case/'receipt.json'
if case.startswith('pinned'):
    assert d['result']=='refused' and d['checks'][-1]['name']=='tests and fault runs'
    assert not receipt.exists()
else:
    r=json.loads(receipt.read_text())
    print(r)
    assert r['revision']==d['revision'] and r['base']==d['base']
    assert d['checks'][-1]['name']=='evidence for criteria'
    assert (d['result'],r['answer'])==(('refused','sat') if case in ('missed','literal') else ('accepted','unsat'))
PY
