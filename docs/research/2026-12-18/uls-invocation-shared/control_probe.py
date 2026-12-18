from pathlib import Path
import hashlib,json,subprocess
root=Path('/trial')
repo=root/'control'
ep=repo/'.kiro/specs/trial/evidence.json'
vp=repo/'.kiro/specs/trial/verdict.json'
sp=next((repo/'.git/lesscode/observations').glob('*/expected.json'))
ledger=repo/'.kiro/ledger.jsonl'
base=(ep.read_bytes(),vp.read_bytes(),sp.read_bytes())
out=root/'controls'
out.mkdir(exist_ok=True)
def canon(obj):return (json.dumps(obj,indent=2)+'\n').encode()
def run():
 p=subprocess.run(['/trial/tools/core','step','record','--repo',str(repo),'--declaration','.kiro/specs/trial/step.json'],capture_output=True,text=True)
 return dict(exit=p.returncode,stdout=p.stdout,stderr=p.stderr)
results={}
for kind in ('changed-source','missing-effect','mixed-attempt','unknown-version'):
 e=json.loads(base[0]);v=json.loads(base[1]);s=json.loads(base[2]);obs=e['criteria'][0]['observation']
 if kind=='changed-source':
  source=obs['shared']['sides']['step']['source']; source[next(iter(source))]='0'*64
 elif kind=='missing-effect':
  obs['shared']['sides']['step']['effects'][0]=None
 elif kind=='mixed-attempt':
  obs['shared']['run']='0'*64
 else:
  obs['receipt']='invocation-v9'
 eb=canon(e);v['observation_sha256']=hashlib.sha256(eb).hexdigest();vb=canon(v)
 s['verdict_sha256']=hashlib.sha256(vb).hexdigest();sb=canon(s)
 ep.write_bytes(eb);vp.write_bytes(vb);sp.write_bytes(sb)
 ledger.unlink(missing_ok=True)
 r=run();r['ledger_written']=ledger.exists()
 results[kind]=r
 (out/(kind+'.evidence.json')).write_bytes(eb)
 (out/(kind+'.verdict.json')).write_bytes(vb)
 (out/(kind+'.expected.json')).write_bytes(sb)
 print(kind,r,flush=True)
 assert r['exit']!=0 and not r['ledger_written'],kind
for p,b in zip((ep,vp,sp),base):p.write_bytes(b)
ledger.unlink(missing_ok=True)
r=run();results['restored']=r
print('restored',r,flush=True)
assert r['exit']==0 and ledger.exists()
(out/'results.json').write_text(json.dumps(results,indent=2)+'\n')
