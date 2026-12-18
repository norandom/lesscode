from pathlib import Path
import subprocess,hashlib,json
repo=Path('/trial/java2');tool='/trial/tools/core';decl='.kiro/specs/trial/step.json'
outputs=['.kiro/specs/trial/verdict.json','.kiro/specs/trial/evidence.json','.kiro/ledger.jsonl']
def git(*args):return subprocess.check_output(['git',*args],cwd=repo).decode().strip()
def call(name,*args,cwd=repo):
 p=subprocess.run([tool,'step',name,*args],cwd=cwd,capture_output=True,timeout=60)
 return dict(action=name,returncode=p.returncode,stdout=p.stdout.decode(),stderr=p.stderr.decode())
rows=[]
assert git('status','--porcelain')==''
rows.append(call('record','--declaration',decl));assert rows[-1]['returncode']==0,rows[-1]
assert all((repo/x).is_file() for x in outputs)
p=subprocess.run(['git','-c','user.name=Trial','-c','user.email=trial@example.org','add','-f','--',*outputs],cwd=repo);assert p.returncode==0
p=subprocess.run(['git','-c','user.name=Trial','-c','user.email=trial@example.org','commit','-qm','publish'],cwd=repo);assert p.returncode==0
rev=git('rev-parse','HEAD');rows.append(call('guard','--branch','main','--revision',rev));assert rows[-1]['returncode']==0,rows[-1]
ledger=(repo/outputs[-1]).read_bytes();rows.append(dict(ledger_sha256=hashlib.sha256(ledger).hexdigest(),revision=rev))
clone=Path('/trial/fresh-java');subprocess.run(['git','clone','-q',str(repo),str(clone)],check=True)
for name,args in [('record',['--declaration',decl]),('guard',['--branch','main','--revision',rev])]:
 row=call(name,*args,cwd=clone);rows.append(row);assert row['returncode']==1,row
assert (repo/outputs[-1]).read_bytes()==ledger
Path('/trial/publish.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps(rows,indent=2))
