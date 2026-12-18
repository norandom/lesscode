from pathlib import Path
import subprocess,json,time
root=Path('/trial');tool='/trial/tools/core';cases={'py':('python','relative_seek'),'js':('javascript','enqueue'),'rs':('rust','try_push_str')}
rows={}
for l,(lang,name) in cases.items():
 start=time.monotonic()
 p=subprocess.run([tool,'deconvolute','leads',str(root/'sources'/l),lang,name],capture_output=True,timeout=30,env={'PATH':'/absent','HOME':'/trial'})
 row=dict(exit=p.returncode,seconds=round(time.monotonic()-start,3),stderr=p.stderr.decode(),output=json.loads(p.stdout) if p.returncode==0 else p.stdout.decode())
 rows[l]=row
 assert row['exit']==0,(l,row)
 (root/(l+'-leads.json')).write_text(json.dumps(row,indent=2)+'\n')
 print(l,row['seconds'],row['output'].get('status'),len(row['output'].get('declarations',[])),row['output'].get('leads'),flush=True)
