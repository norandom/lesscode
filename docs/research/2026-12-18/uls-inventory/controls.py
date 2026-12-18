from pathlib import Path
import json,hashlib,os
w=Path(os.environ['W']);data=json.loads((w/'inventory.json').read_bytes());roots=w/'sources';rows={}
def digest(files):
 h=hashlib.sha256()
 for name,body in sorted(files.items()):h.update(name.encode()+b'\0'+hashlib.sha256(body).digest())
 return h.hexdigest()
for l in ['py','js','ts','java-src','rs']:
 root=roots/l;files={str(p.relative_to(root)):p.read_bytes() for p in root.rglob('*') if p.is_file()}
 assert digest(files)==data[l]['snapshot']
 manifest=data[l]['manifests'][0];test=next((x for x in data[l]['test_examples'] if x in files),None)
 alt=dict(files);alt[manifest]+=b'\n';assert digest(alt)!=data[l]['snapshot']
 if test:
  alt=dict(files);alt[test]+=b'\n';assert digest(alt)!=data[l]['snapshot']
 alt=dict(files);del alt[manifest];assert digest(alt)!=data[l]['snapshot']
 original=len(data[l]['methods'])
 if original==1:
  alt=dict(files);path=data[l]['methods'][0][0];alt['copy/'+path]=files[path]
  assert digest(alt)!=data[l]['snapshot']
 rows[l]=dict(manifest=manifest,test=test,manifest_change=True,test_change=bool(test),missing_manifest=True,
  original_candidates=original,copied_candidate_ambiguous=original==1)
# A nested manifest is a separate component, not evidence about the five upstream distributions.
files={'package.json':b'{"name":"outer"}','packages/inner/package.json':b'{"name":"inner"}'}
assert len([p for p in files if p.endswith('package.json')])==2
rows['nested_control']=dict(manifests=sorted(files),distinct=True,synthetic=True)
(w/'controls.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps(rows,indent=2))
