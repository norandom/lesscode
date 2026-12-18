from pathlib import Path
import os,json,hashlib,subprocess,re,shutil
w=Path(os.environ['W']);kit=w/'routed'
repo=w/'java2';subprocess.run(['git','clone','-q','-b','main',str(w/'java.bundle'),str(repo)],check=True)
def git(*args):return subprocess.check_output(['git',*args],cwd=repo)
old=git('rev-parse','HEAD').decode().strip();base=git('rev-parse','HEAD~3').decode().strip()
review=json.loads((kit/'review.json').read_bytes());pin=review['java'];doc=pin['doc'];rule=doc['observation_v1']['worker']
op=rule['op'];test=doc['test_paths'][0];files={name:git('show',old+'~'+n+':'+op) for name,n in [('fault','1'),('repair','0')]}
git('switch','-q','-c','revised',base);git('branch','-D','main');git('branch','-m','revised','main')
a=json.loads((repo/'derive.json').read_bytes());state=(repo/'reference.txt').read_text().rstrip('\n')
def checked(plan):return plan['code'].replace('//VERIFY',plan['check'].replace('EXPECTED',json.dumps(state,ensure_ascii=False)))
previous=checked(a).encode();p=repo/test;raw=p.read_bytes();assert raw.endswith(previous)
expected=state.split('|')[:-1];count=[0]
def early(m):
 i=count[0];count[0]+=1
 want=expected[i].split('/')[0]+'/'
 return ('if(!__uls.substring(__uls.lastIndexOf("|")+1).equals('+json.dumps(want)+'))throw new java.lang.AssertionError('+json.dumps('operation outcome differs in case '+str(i))+');'+m.group())
a['code'],n=re.subn(r'__uls\+=java\.lang\.String\.valueOf',early,a['code']);assert n==len(expected)==len(a['cases'])
(repo/'derive.json').write_text(json.dumps(a,sort_keys=True,indent=2)+'\n')
p.write_bytes(raw[:-len(previous)]+checked(a).encode())
git('add','derive.json',test);subprocess.run(['git','-c','user.name=Trial','-c','user.email=trial@example.org','commit','-qm','reviewed early outcome test'],cwd=repo,check=True)
newbase=git('rev-parse','HEAD').decode().strip();doc['base']=newbase
rule['plan']=hashlib.sha256((repo/'derive.json').read_bytes()).hexdigest();rule['files'][test]=hashlib.sha256(p.read_bytes()).hexdigest()
rawtree=git('ls-tree','-r',newbase).decode();pin['tree']={row.split('\t')[1]:row.split('\t')[0].split()[2] for row in rawtree.splitlines()}
del doc['observation_v1']['reviewed'];doc['observation_v1']['reviewed']=hashlib.sha256(json.dumps(pin,sort_keys=True).encode()).hexdigest()
(kit/'review.json').write_text(json.dumps(review,sort_keys=True)+'\n')
q=repo/'.kiro/specs/trial/step.json';q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(doc,sort_keys=True)+'\n')
git('add','-f',str(q.relative_to(repo)))
for name in ['declaration','fault','repair']:
 if name!='declaration':(repo/op).write_bytes(files[name]);git('add',op)
 subprocess.run(['git','-c','user.name=Trial','-c','user.email=trial@example.org','commit','-qm',name],cwd=repo,check=True)
assert git('status','--porcelain')==b''
print('base',newbase,'policy',doc['observation_v1']['reviewed'],'plan',rule['plan'],'head',git('rev-parse','HEAD').decode().strip(),flush=True)
