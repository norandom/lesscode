from pathlib import Path
import subprocess,json
repo=Path('/trial/java2');decl='.kiro/specs/trial/step.json';core='/trial/tools/core'
if subprocess.check_output(['git','log','-1','--format=%s'],cwd=repo).strip()==b'stale source':
 subprocess.run(['git','reset','--hard','HEAD^'],cwd=repo,check=True,capture_output=True)
rev=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()
before=(repo/'.kiro/ledger.jsonl').read_bytes();out=[]
for cmd in [['record','--declaration',decl],['guard','--branch','main','--revision',rev]]:
 p=subprocess.run([core,'step',*cmd],cwd=repo,capture_output=True,timeout=60)
 row=[cmd[0],p.returncode,(p.stdout+p.stderr).decode().strip()];out.append(row)
 assert p.returncode==1 and ('inactive policy' in row[-1] or 'missing active review' in row[-1]),row
assert (repo/'.kiro/ledger.jsonl').read_bytes()==before
Path('/trial/policy.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
