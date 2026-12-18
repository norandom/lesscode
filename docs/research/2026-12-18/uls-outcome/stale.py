from pathlib import Path
import subprocess,json,hashlib
repo=Path('/trial/java2');decl='.kiro/specs/trial/step.json';core='/trial/tools/core'
doc=json.loads((repo/decl).read_bytes());op=doc['observation_v1']['worker']['op'];before=(repo/'.kiro/ledger.jsonl').read_bytes()
with (repo/op).open('ab') as f:f.write(b'\n')
subprocess.run(['git','-c','user.name=Trial','-c','user.email=trial@example.org','add',op],cwd=repo,check=True)
subprocess.run(['git','-c','user.name=Trial','-c','user.email=trial@example.org','commit','-qm','stale source'],cwd=repo,check=True)
rev=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()
out=[]
for cmd in [['record','--declaration',decl],['guard','--branch','main','--revision',rev]]:
 p=subprocess.run([core,'step',*cmd],cwd=repo,capture_output=True,timeout=60)
 out.append([cmd[0],p.returncode,(p.stdout+p.stderr).decode().strip()]);assert p.returncode==1
assert (repo/'.kiro/ledger.jsonl').read_bytes()==before
Path('/trial/stale.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
