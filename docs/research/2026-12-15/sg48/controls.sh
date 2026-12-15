#!/usr/bin/env bash
set -euo pipefail
source probes.sh
out=/trial/planning
contract=$out/csv.json
prior=$out/scheduled.json
z3=/trial/java/z3
cd csv
baseline
echo '# changed' >> compile.sh
drift build 3
git switch -q main
echo '// changed' >> GuardReplay.java
drift observer 3
git switch -q main
sed -i '/public CSVRecord next() {/a\            System.err.println("next");' src/main/java/org/apache/commons/csv/CSVParser.java
drift effect 3
mkdir /trial/java/unsupported
cp -r src GuardReplay.java /trial/java/unsupported/
git switch -q main
sed '/"exception":\[/d' "$contract" > "$out/omitted-profile.json"
probe omitted 3 "$z3" - "$out/omitted-profile.json"
grep -q 'unmapped exception' "$out/omitted.json"
probe restored 0 "$z3" "$prior"
for file in compile.sh GuardReplay.java io.jar pom.xml; do cmp "$file" "../java/$file"; done
diff -r src ../java/src
git log --format=fuller -p main..build main..observer main..effect > "$out/changes.patch"
git ls-tree -r HEAD > "$out/inventory"
python3 - <<'PY'
import json
from pathlib import Path
out = Path('/trial/planning')
plan = json.loads((out/'scheduled.json').read_bytes())
assert plan['smt']=='required' and plan['adapter']=='sg43-csv'
assert plan['domain']['cases']==121 and len(plan['scope']['files'])==13
assert set(plan['observations'])=={'count','events','exception','results'}
assert all(plan['observations'].values()) and not plan['issues']
assert plan['ordinary']==['java','-cp','base/classes:io.jar','GuardReplay','all']
for name in ['effect','build','observer','omitted']:
    blocked=json.loads((out/(name+'.json')).read_bytes())
    assert blocked['smt']=='withheld' and blocked['adapter'] is None
    assert blocked['ordinary']==plan['ordinary'] and blocked['issues']
print('Ready for SG43 controls')
PY
