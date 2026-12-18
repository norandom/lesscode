"""Read-only R386 comparison of archived uls-shared-v2 wire shapes."""
from pathlib import Path
import hashlib
import json

root = Path(__file__).parents[1]
out = Path(__file__).parent
files = {
    'r364-full': 'uls-invocation-shared/evidence/repair.evidence.json',
    'r365-compact': 'uls-compact-receipt/evidence/repair.evidence.json',
    'r373-python-join': 'uls-python-evidence-join/record.json',
    'r378-javascript-join': 'uls-js-evidence-join/record.json',
    'r380-present-reader': 'uls-python-present-reader/record.json',
    'r385-process-reader': 'uls-python-attempt-reader/record.json',
}


def shared(value):
    if isinstance(value, dict):
        if value.get('schema') == 'uls-shared-v2':
            return value
        for child in value.values():
            found = shared(child)
            if found is not None:
                return found
    elif isinstance(value, list):
        for child in value:
            found = shared(child)
            if found is not None:
                return found
    return None


def problems(value):
    issues = []
    if not isinstance(value.get('run'), str):
        issues.append('run:string absent')
    sides = value.get('sides')
    if not isinstance(sides, dict):
        return issues + ['sides:object absent']
    for name in ('base', 'step'):
        side = sides.get(name)
        if not isinstance(side, dict):
            issues.append('sides.' + name + ':object absent')
            continue
        if not isinstance(side.get('calls'), str):
            issues.append('sides.' + name + '.calls:pointer absent')
        refs = side.get('references')
        if not isinstance(refs, list) or not refs:
            issues.append('sides.' + name + '.references:list absent')
        elif any(not isinstance(row, dict) or
                 not all(isinstance(row.get(k), str) for k in
                         ('effects', 'effects_sha256', 'loaded', 'loaded_sha256'))
                 for row in refs):
            issues.append('sides.' + name + '.references:compact entries absent')
    return issues


rows = {}
for name, relative in files.items():
    path = root / relative
    data = path.read_bytes()
    value = shared(json.loads(data))
    assert value is not None, relative
    rows[name] = {'artifact': relative, 'sha256': hashlib.sha256(data).hexdigest(),
                  'keys': sorted(value), 'status': value.get('status'),
                  'open_count': len(value.get('open', [])),
                  'issues_vs_r365_compact': problems(value)}

assert rows['r365-compact']['issues_vs_r365_compact'] == []
assert all(rows[name]['issues_vs_r365_compact'] for name in rows if name != 'r365-compact')
v3 = json.loads((root / 'uls-compact-receipt/v3-matrix.json').read_text())
assert len(v3) == 6 and all(row['legacy'] == row['core'] for row in v3.values())
controls = json.loads((root / 'uls-compact-receipt/controls/results.json').read_text())
assert all(controls[name]['exit'] == 1 and not controls[name]['ledger_written']
           for name in ('changed-source', 'missing-effect', 'mixed-attempt', 'unknown-version'))
result = {'decision': 'same-marker-incompatible', 'rows': rows,
          'r365_v3_equal_decisions': len(v3), 'r365_adverse_refusals': 4}
(out / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({'decision': result['decision'],
                  'incompatible': [k for k in rows if rows[k]['issues_vs_r365_compact']],
                  'v3_equal': len(v3), 'adverse_refusals': 4}))
