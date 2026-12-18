from pathlib import Path
import subprocess,hashlib,json,shutil
w=Path('/trial');kit=w/'routed';repo=w/'java3'
subprocess.run(['git','clone','-q','-b','main',str(w/'java.bundle'),str(repo)],check=True)
def git(*args):return subprocess.check_output(['git',*args],cwd=repo)
old=git('rev-parse','HEAD').decode().strip();original=git('rev-parse','HEAD~3').decode().strip()
review=json.loads((kit/'review.json').read_bytes());pin=review['java'];doc=pin['doc'];rule=doc['observation_v1']['worker'];op=rule['op'];test=doc['test_paths'][0]
files={name:git('show',old+'~'+n+':'+op) for name,n in [('fault','1'),('repair','0')]}
git('switch','-q','-c','revised',original);git('branch','-D','main');git('branch','-m','revised','main')
plan=json.loads((w/'generator-plan.json').read_bytes())
p=repo/test;p.write_bytes((w/'generator-roots/java'/test).read_bytes());(repo/'derive.json').write_text(json.dumps(plan,sort_keys=True,indent=2)+'\n')
git('add','derive.json',test);subprocess.run(['git','-c','user.name=Trial','-c','user.email=trial@example.org','commit','-qm','generated early outcome test'],cwd=repo,check=True)
base=git('rev-parse','HEAD').decode().strip();doc['base']=base
rule['plan']=hashlib.sha256((repo/'derive.json').read_bytes()).hexdigest();rule['files'][test]=hashlib.sha256(p.read_bytes()).hexdigest()
raw=git('ls-tree','-r',base).decode();pin['tree']={row.split('\t')[1]:row.split('\t')[0].split()[2] for row in raw.splitlines()}
support=['observe.py','runner.sh','trace.mjs','controls.py','measure.py','common.py'];rule['adapter']=hashlib.sha256(b''.join((kit/s).read_bytes() for s in support)).hexdigest()
del doc['observation_v1']['reviewed'];doc['observation_v1']['reviewed']=hashlib.sha256(json.dumps(pin,sort_keys=True).encode()).hexdigest()
(kit/'review.json').write_text(json.dumps(review,sort_keys=True)+'\n')
q=repo/'.kiro/specs/trial/step.json';q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(doc,sort_keys=True)+'\n');git('add','-f',str(q.relative_to(repo)))
for name in ['declaration','fault','repair']:
 if name!='declaration':(repo/op).write_bytes(files[name]);git('add',op)
 subprocess.run(['git','-c','user.name=Trial','-c','user.email=trial@example.org','commit','-qm',name],cwd=repo,check=True)
assert git('status','--porcelain')==b''
print('base',base,'policy',doc['observation_v1']['reviewed'],'plan',rule['plan'],'head',git('rev-parse','HEAD').decode().strip(),flush=True)
