from pathlib import Path
import subprocess,hashlib,json,time
root=Path('/trial');w=root/'generator-roots/java';candidate=root/'java2';op='org/apache/commons/collections4/queue/CircularFifoQueue.java';p=w/op
source=(candidate/op).read_bytes();assert source.count(b'end >= maxElements')==1
mutants={'branch':(source.replace(b'end >= maxElements',b'end > maxElements',1),'5ac9f991be3c1ad18fb1b9cca420222c97208ac69fc17c2ae7fa8ccaa856e404'),
 'reset':(source.replace(b'if (end >= maxElements) {\r\n            end = 0;',b'if (end >= maxElements) {\r\n            ;',1),'5b10702c74655693aa8b020e129be2e5038158a8234c57fec89c56737b2e157c')}
rows=[]
for name,body in [('repair',source),*[(k,v[0]) for k,v in mutants.items()]]:
 if name in mutants:assert hashlib.sha256(body).hexdigest()==mutants[name][1]
 p.write_bytes(body);start=time.monotonic()
 build=subprocess.run(['/bin/sh','/kit/runner.sh','java','build','org/apache/commons/collections4/queue/CircularFifoQueueTest.java'],cwd=w,capture_output=True,timeout=30)
 assert build.returncode==0,(name,build.stderr[-600:])
 test=subprocess.run(['/bin/sh','/kit/runner.sh','java','tests','org/apache/commons/collections4/queue/CircularFifoQueueTest.java'],cwd=w,capture_output=True,timeout=15)
 output=(test.stdout+test.stderr).decode();row=dict(name=name,sha256=hashlib.sha256(body).hexdigest(),exit=test.returncode,seconds=round(time.monotonic()-start,3),early=('operation outcome differs in case 0' in output))
 rows.append(row);assert (test.returncode==0 if name=='repair' else test.returncode!=0 and row['early']),row
p.write_bytes(source)
(root/'generator-mutants.json').write_text(json.dumps(rows,indent=2)+'\n');print(rows,flush=True)
