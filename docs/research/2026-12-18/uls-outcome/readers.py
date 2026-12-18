from pathlib import Path
import subprocess,json,hashlib
repo=Path('/trial/java2');decl='.kiro/specs/trial/step.json';ledger=(repo/'.kiro/ledger.jsonl').read_bytes()
rev=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip();rows=[]
for reader in ['/trial/tools/previous','/trial/tools/core']:
 for command in [['record','--declaration',decl],['guard','--branch','main','--revision',rev]]:
  p=subprocess.run([reader,'step',*command],cwd=repo,capture_output=True,timeout=60)
  row=[Path(reader).name,command[0],p.returncode,(p.stdout+p.stderr).decode().strip()]
  rows.append(row);assert p.returncode==0,row
assert rows[0][2:]==rows[2][2:] and rows[1][2:]==rows[3][2:]
assert (repo/'.kiro/ledger.jsonl').read_bytes()==ledger
Path('/trial/readers.json').write_text(json.dumps(rows,indent=2)+'\n');print(rows)
