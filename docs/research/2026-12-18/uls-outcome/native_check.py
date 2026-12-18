from pathlib import Path
import subprocess,hashlib,json,time,os
repo=Path('/trial/java');work=Path('/trial/jobs/java/revised');work.parent.mkdir(parents=True,exist_ok=True)
def git(*args):return subprocess.check_output(['git',*args],cwd=repo)
def snap():
 return dict(head=git('rev-parse','HEAD').decode().strip(),status=git('status','--porcelain').decode(),
   refs=git('show-ref','--head').decode(),index=hashlib.sha256((repo/'.git/index').read_bytes()).hexdigest(),
   files={str(p.relative_to(repo)):hashlib.sha256(p.read_bytes()).hexdigest() for p in repo.rglob('*') if '.git' not in p.relative_to(repo).parts and p.is_file()})
before=snap();assert before['status']==''
t=time.monotonic()
cmd=['/trial/tools/core','step','check','--declaration','.kiro/specs/trial/step.json','--work',str(work),'--workers','1']
p=subprocess.run(cmd,cwd=repo,capture_output=True,timeout=480)
after=snap();assert after==before
result=dict(returncode=p.returncode,seconds=round(time.monotonic()-t,3),stdout=p.stdout.decode(),stderr=p.stderr.decode(),checkout_equal=True)
Path('/trial/native-result.json').write_text(json.dumps(result,indent=2)+'\n')
print(result,flush=True)
