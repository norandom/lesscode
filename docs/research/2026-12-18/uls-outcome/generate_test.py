from pathlib import Path
import subprocess,shutil,json,os,hashlib,time
root=Path('/trial');prior=root/'prior/logs';specs={'py':('python','relative_seek'),'js':('javascript','enqueue'),'ts':('typescript','dequeue'),'java':('java','add'),'rs':('rust','try_push_str')}
import sys
sys.path.insert(0,'/kit')
from measure import checked
results={}
for l,(lang,name) in specs.items():
 old=prior/l;doc=json.loads((old/'review.json').read_bytes())['doc'];plan=json.loads((old/'derive.out').read_bytes())
 repo=root/'generator-clones'/l;repo.parent.mkdir(parents=True,exist_ok=True)
 subprocess.run(['git','clone','-q','-b','main',str(old/'history.bundle'),str(repo)],check=True)
 subprocess.run(['git','checkout','-q',doc['base']],cwd=repo,check=True)
 work=root/'generator-roots'/l
 shutil.copytree(repo,work,ignore=shutil.ignore_patterns('.git'))
 test=doc['test_paths'][0];p=work/test;reference=(work/'reference.txt').read_text().rstrip('\n')
 suffix=checked(plan,reference).encode();raw=p.read_bytes();assert raw.endswith(suffix),(l,'suffix')
 p.write_bytes(raw[:-len(suffix)])
 for file in ['derive.json','worker.json','reference.txt']:(work/file).unlink()
 if l=='js':shutil.rmtree(work/'boundary')
 lead=subprocess.run(['/trial/tools/core','deconvolute','leads',str(work),lang,name],capture_output=True,timeout=30)
 assert lead.returncode==0,(l,lead.stderr[-300:]);snapshot=json.loads(lead.stdout)['snapshot']
 run=subprocess.run(['/trial/tools/core','deconvolute','amplify',str(work),lang,name,snapshot],capture_output=True,timeout=30)
 assert run.returncode==0,(l,run.stderr[-300:]);fresh=json.loads(run.stdout)
 assert fresh.keys()==plan.keys() and all(fresh[k]==v for k,v in plan.items() if k!='code'),(l,'plan fields')
 if l=='java':
  for i in range(len(plan['cases'])):assert fresh['code'].count('//OUTCOME_CHECK_'+str(i))==1
 else:assert fresh['code']==plan['code'],(l,'code changed')
 results[l]=dict(snapshot=snapshot,plan_sha256=hashlib.sha256(run.stdout).hexdigest(),cases=len(plan['cases']),unchanged=(l!='java'))
 if l=='java':
  with p.open('ab') as f:f.write(checked(fresh,reference).encode())
  start=time.monotonic()
  for action in ['build','tests']:
   cmd=['/bin/sh','/kit/runner.sh',l,action,test]
   done=subprocess.run(cmd,cwd=work,capture_output=True,timeout=30)
   assert done.returncode==0,(action,done.stdout[-500:],done.stderr[-700:])
  results[l]['seconds']=round(time.monotonic()-start,3)
  results[l]['reference']=reference
  results[l]['generated_sha256']=hashlib.sha256(fresh['code'].encode()).hexdigest()
(root/'generator-results.json').write_text(json.dumps(results,indent=2)+'\n')
print(results,flush=True)
