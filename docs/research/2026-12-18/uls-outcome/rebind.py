from pathlib import Path
import os,json,hashlib,subprocess,tarfile
w=Path(os.environ['W']);kit=w/'routed'
review=json.loads((kit/'review.json').read_bytes())
pin=review['java'];doc=pin['doc'];rule=doc['observation_v1']['worker']
support=['observe.py','runner.sh','trace.mjs','controls.py','measure.py','common.py']
rule['adapter']=hashlib.sha256(b''.join((kit/s).read_bytes() for s in support)).hexdigest()
del doc['observation_v1']['reviewed']
doc['observation_v1']['reviewed']=hashlib.sha256(json.dumps(pin,sort_keys=True).encode()).hexdigest()
(kit/'review.json').write_text(json.dumps(review,sort_keys=True)+'\n')
archive=Path('docs/research/2026-12-18/uls-automatic/records.tar.xz')
with tarfile.open(archive,'r:xz') as t:(w/'java.bundle').write_bytes(t.extractfile('logs/java/history.bundle').read())
repo=w/'java';subprocess.run(['git','clone','-q','-b','main',str(w/'java.bundle'),str(repo)],check=True)
def git(*args):return subprocess.check_output(['git',*args],cwd=repo)
old=git('rev-parse','HEAD').decode().strip()
op=rule['op'];decl='.kiro/specs/trial/step.json';base=doc['base']
files={name:git('show',old+'~'+n+':'+op) for name,n in [('fault','1'),('repair','0')]}
git('switch','-q','-c','revised',base)
git('branch','-D','main');git('branch','-m','revised','main')
p=repo/decl;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(doc,sort_keys=True)+'\n')
git('add','-f',decl)
for name in ['declaration','fault','repair']:
 if name!='declaration':(repo/op).write_bytes(files[name]);git('add',op)
 subprocess.run(['git','-c','user.name=Trial','-c','user.email=trial@example.org','commit','-qm',name],cwd=repo,check=True)
assert git('status','--porcelain')==b''
print('policy',doc['observation_v1']['reviewed'],'adapter',rule['adapter'],'head',git('rev-parse','HEAD').decode().strip(),flush=True)
