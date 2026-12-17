from pathlib import Path
import hashlib,json,os,shutil,subprocess,time,uuid
from filters import script

root=Path('/trial')
core='/trial/tools/core'
node='/trial/tools/node'
logs=root/'logs'
digest=lambda b:hashlib.sha256(b).hexdigest()
sha=lambda p:digest(p.read_bytes())
read=lambda p:json.loads(p.read_bytes())
save=lambda p,data:p.write_text(json.dumps(data,sort_keys=True)+'\n')
def run(lang,dst,stage,work,args,rc=0,**env):
    ledger=logs/(lang+'.jsonl')
    calls=list(map(json.loads,ledger.read_text().splitlines())) if ledger.exists() else []
    t=time.time_ns()
    assert len(calls)<40 and sum(a[3]-a[2] for a in calls)<315e9 and (not calls or t-calls[0][2]<1155e9)
    p=subprocess.run(['/usr/bin/timeout','45',*args],cwd=work,env={**os.environ,'NO_COLOR':'1',**env},capture_output=True)
    end=time.time_ns()
    for ext,data in [('out',p.stdout),('err',p.stderr)]:
        with (dst/(stage+'.'+ext)).open('xb') as f: f.write(data)
    with ledger.open('a') as f: print(json.dumps([str(dst.relative_to(logs)),stage,t,end,p.returncode,str(work),args,env]),file=f)
    print(lang,dst.name,stage,p.returncode,round((end-t)/1e9,3),flush=True)
    assert p.returncode==rc,(stage,p.stdout[-250:],p.stderr[-300:])
    return p.stdout

def plan(lang,dst,w,grammar,roles):
    req={p:[grammar,role,sha(w/p)] for p,role in roles.items()}
    save(dst/'request',req)
    args=[core,'deconvolute','probe',str(w),str(dst/'request')]
    generated=json.loads(run(lang,dst,'plan',w,args,PATH='/missing'))
    assert generated.keys()==roles.keys()
    for path,row in generated.items():
        assert row['before']==req[path][2] and row['pack']
        data=(w/path).read_bytes()
        for pos,code in row['edits']:
            data=data[:pos]+code.encode()+data[pos:]
        assert digest(data)==row['after']
    return generated

def install(w,generated):
    for path,row in generated.items():
        data=(w/path).read_bytes()
        assert digest(data)==row['before']
        for pos,code in row['edits']:
            data=data[:pos]+code.encode()+data[pos:]
        assert digest(data)==row['after']
        (w/path).write_bytes(data)

def events(dst,trace,token,generated,missing=False):
    rows=list(map(json.loads,(dst/trace).read_text().splitlines()))
    assert len({r[1] for r in rows})==1 and all(r[0]==token for r in rows)
    assert {r[3]:r[4:] for r in rows if r[2]=='module'}=={p:[v['before'],v['after']] for p,v in generated.items()}
    return [r[2:] for r in rows if r[2]!='module']

def copy(lang,key):
    dst=logs/lang/key
    dst.mkdir(parents=True)
    w=root/'work'/lang/key
    source=root/'slices/frozen'/lang
    spec=read(source/'spec.json')
    shutil.copytree(source/'base',w)
    shutil.copyfile(source/'regression',w/spec['regression'])
    if key=='fault': shutil.copyfile(source/'fault',w/spec['site'])
    return dst,w,spec

def manifest(w):
    return {str(p.relative_to(w)):sha(p) for p in sorted(w.rglob('*')) if p.is_file()}
