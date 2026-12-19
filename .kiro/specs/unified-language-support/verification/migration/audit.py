"""Verify current outcomes against production and historical evidence separately."""
import hashlib, json
from pathlib import Path
assert __debug__
root=Path('/trial')
final=root/'final'
def load(path): return json.loads(path.read_bytes())
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
comp=load(final/'migration/decisions.json')
for name in ['decisions.json','progress.json']:
    assert (final/'migration'/name).read_bytes()==(root/'replay/migration'/name).read_bytes()
assert comp['pre_A']['cases']==312 and comp['pre_A']['all_changes']==0
assert comp['R341']['newly_refused']==60 and comp['R341']['newly_accepted']==0
assert load(root/'hist/final.json')==load(Path(__file__).parent.parent/'legacy-comparison.json')
tools={}
for key in ('intact','python','typescript','javascript','java','rust'):
    row=load(final/'isolation'/(key+'.json'))
    assert row==load(root/'isolation'/(key+'.json'))
    assert len(row)==5
    assert {k for k,v in row.items() if v}==({'javascript','typescript'} if key=='javascript' else set() if key=='intact' else {key})
    assert all(v in [0,2] for v in row.values())
    tools[key]=row
data=load(root/'structural.json')
assert len(data)==5 and all(len(row)==5 and all(rc==0 for rc,_ in row.values()) for row in data.values())
print(json.dumps(dict(engine=sha(final/'bin/lesscode-core'),legacy=comp,
    paired_decisions=sha(final/'migration/progress.json'),execution=tools,empty_path=data),indent=2))
