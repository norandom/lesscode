from pathlib import Path
import subprocess,shutil,json,time
root=Path('/trial');tool='/trial/tools/core';cases={'py':('python','relative_seek','tests/test_more.py'),'js':('javascript','enqueue','test.js'),'rs':('rust','try_push_str','tests/tests.rs')}
rows={}
for l,(lang,name,test) in cases.items():
 original=json.loads((root/(l+'-leads.json')).read_bytes())['output'];snapshot=original['snapshot']
 source=root/'sources'/l
 stale=root/'controls'/l/'stale';stale.parent.mkdir(parents=True,exist_ok=True);shutil.copytree(source,stale)
 p=stale/test;raw=p.read_bytes()
 if l=='js':
  assert b"from './index.js'" in raw
  p.write_bytes(raw.replace(b"from './index.js'",b"from './missing.js'",1))
 else:p.write_bytes(raw+b'\n')
 cmd=[tool,'deconvolute','leads',str(stale),lang,name,snapshot]
 q=subprocess.run(cmd,capture_output=True,timeout=30,env={'PATH':'/absent','HOME':'/trial'})
 rows[l+'-stale']=dict(exit=q.returncode,stderr=q.stderr.decode(),source=str(p.relative_to(stale)))
 assert q.returncode!=0 and 'stale input' in q.stderr.decode(),rows[l+'-stale']
 copied=root/'controls'/l/'duplicate';shutil.copytree(source,copied)
 operation=original['declarations'][0][0];target=copied/'copy'/Path(operation).name;target.parent.mkdir(parents=True);shutil.copyfile(copied/operation,target)
 q=subprocess.run([tool,'deconvolute','leads',str(copied),lang,name],capture_output=True,timeout=30,env={'PATH':'/absent','HOME':'/trial'})
 assert q.returncode==0,(l,q.stderr.decode())
 data=json.loads(q.stdout);rows[l+'-duplicate']=dict(exit=q.returncode,status=data['status'],candidates=len(data['declarations']),complete=data['complete'])
 assert len(data['declarations'])>=2 and data['status']!='candidate',rows[l+'-duplicate']
(root/'controls.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps(rows,indent=2))
