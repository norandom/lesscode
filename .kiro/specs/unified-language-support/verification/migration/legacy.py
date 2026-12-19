from pathlib import Path
import subprocess,json,os
root=Path('/trial/hist')
result=[]
for line in (root/'first/log').read_text().splitlines():
    key,status,_,_,args=json.loads(line)
    if not key.startswith(('py-','ts-','java-','rs-')):continue
    run=subprocess.run(['/trial/final/bin/lesscode-core',*args],cwd=root,capture_output=True,env={'PATH':'/absent','HOME':'/trial'},timeout=90)
    result.append([key,status,status==run.returncode,(root/'first'/(key+'.out')).read_bytes()==run.stdout,(root/'first'/(key+'.err')).read_bytes()==run.stderr])
    print(result[-1],flush=True)
(root/'final.json').write_text(json.dumps(result,indent=2)+'\n')
assert len(result)==16 and all(all(r[2:]) for r in result)
