"""Direct production reads without rerunning the archived projects."""
import json
from pathlib import Path
import subprocess
import time

for tag,lang,source,seed,line in [
    ('py','python','src/itsdangerous/serializer.py','load',336),
    ('ts','typescript','src/v4.ts','v4',15),
    ('js','javascript','src/v4.js','v4',7),
    ('java','java','src/main/java/org/apache/commons/csv/Lexer.java','nextToken',107),
    ('rs','rust','src/bits.rs','push_alphanumeric_data',324),
]:
    command=['/core','deconvolute','discover','--reviewed','--root',f'cases/{tag}',
             '--lang',lang,'--file',source,'--function',seed]
    start=time.time()
    try:
        p=subprocess.run(command,capture_output=True,timeout=45)
        status,out,err=p.returncode,p.stdout,p.stderr
    except subprocess.TimeoutExpired as e:
        status,out,err=124,e.stdout or b'',e.stderr or b''
    Path(tag+'.out').write_bytes(out)
    Path(tag+'.err').write_bytes(err)
    print(tag,status,start,time.time(),command,flush=True)
    if status:
        print(err.decode()[:400])
        continue
    r=json.loads(out)
    print('tests',sorted(set(r['graph']['direct_tests']+r['graph']['indirect_tests'])))
    for b in r['bindings']:
        path,i=b['use']
        if path==source and b['span'][0]==line:
            print(r['leads'][path]['calls'][i]['expression'],b['static_target'],
                  [(d['definition'],d['gap']) for d in b['alternatives']])
