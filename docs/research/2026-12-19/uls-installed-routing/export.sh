set -euo pipefail
cd "$Z"
python3 - <<'PY'
from pathlib import Path
import json
p=Path('native/complexity-budgets.json')
v=json.loads(p.read_bytes())
for name in ['adapters/driver/selected.rs','step/publication.rs']:
    assert not any(b['path']==name for b in v['files'])
    v['files'].append(dict(path=name,max_logical_units=300,owner='unified-language-support',
       allocation='Disposable versioned publication control',disposition=None))
p.write_text(json.dumps(v,indent=1)+'\n')
PY
sha256sum native/src/step/{attempt,check,record,declaration,publication,plan,evidence}.rs native/src/adapters/driver/{selected,run_command}.rs native/tests/{observed_override.rs,fixtures/{oracle.json,py.bundle,js.bundle}} native/complexity-budgets.json > "$V/installed-inputs.sha256"
timeout 1740 dagger call evidence --source . --revision local-working-tree export --path "$V/installed" > "$V/installed.log" 2>&1 || { tail -18 "$V/installed.log";exit 1; }
cd "$V/installed"
grep -H . *.exit-code
date -Iseconds
