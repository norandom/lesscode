from pathlib import Path
import subprocess,json,time
root=Path('/trial');tool='/trial/tools/core'
for l,lang,name in [('ts','typescript','dequeue'),('java','java','add')]:
 start=time.monotonic()
 p=subprocess.run([tool,'deconvolute','leads',str(root/'sources'/l),lang,name],capture_output=True,timeout=45,env={'PATH':'/absent','HOME':'/trial'})
 row=dict(exit=p.returncode,seconds=round(time.monotonic()-start,3),stderr=p.stderr.decode(),output=json.loads(p.stdout) if p.returncode==0 else p.stdout.decode())
 (root/(l+'-leads.json')).write_text(json.dumps(row,indent=2)+'\n')
 assert row['exit']==0,(l,row['stderr'][:350])
 out=row['output'];print(l,row['seconds'],out['status'],len(out['declarations']),len(out['leads']),len(out['gaps']),flush=True)
