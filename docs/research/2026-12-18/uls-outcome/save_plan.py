from pathlib import Path
import subprocess,json,shutil
w=Path('/trial');root=w/'generator-roots/java';source='org/apache/commons/collections4/queue/CircularFifoQueue.java';test='org/apache/commons/collections4/queue/CircularFifoQueueTest.java'
(root/source).write_bytes((w/'generator-clones/java'/source).read_bytes())
p=root/test;raw=p.read_bytes();mark=b'\nclass AmplifiedTest';assert raw.count(mark)==1
(w/'generator-test.java').write_bytes(raw);p.write_bytes(raw[:raw.index(mark)])
lead=subprocess.run(['/trial/tools/core','deconvolute','leads',str(root),'java','add'],capture_output=True,timeout=30);assert lead.returncode==0,lead.stderr
snapshot=json.loads(lead.stdout)['snapshot'];run=subprocess.run(['/trial/tools/core','deconvolute','amplify',str(root),'java','add',snapshot],capture_output=True,timeout=30);assert run.returncode==0,run.stderr
plan=json.loads(run.stdout);assert len(plan['cases'])==4 and all(plan['code'].count('//OUTCOME_CHECK_'+str(i))==1 for i in range(4))
(w/'generator-plan.json').write_text(json.dumps(plan,sort_keys=True,indent=2)+'\n')
p.write_bytes(raw)
print(snapshot,flush=True)
