from pathlib import Path
import json,re,os
w=Path(os.environ['W']);p=w/'inventory.json';data=json.loads(p.read_bytes())
assert data['rs']['methods']==[]
root=w/'sources/rs';found=[]
for f in sorted(root.rglob('*.rs')):
 for n,line in enumerate(f.read_text(errors='replace').splitlines(),1):
  if re.search(r'\bfn\s+try_push_str(?:<[^>]+>)?\s*\(',line):found.append([str(f.relative_to(root)),n,line.strip()[:120]])
assert len(found)==1,found
data['rs']['methods']=found
p.write_text(json.dumps(data,indent=2)+'\n')
print('corrected Rust',found)
