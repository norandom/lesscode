from pathlib import Path
import json,time,os,shutil,hashlib,subprocess,sys
root=Path('/trial')
tool='/trial/tools/core'
logs=root/'logs'
specs={'py':('python','relative_seek'),'js':('javascript','enqueue'),'ts':('typescript','dequeue'),
       'java':('java','add'),'rs':('rust','try_push_str')}
def read(p): return json.loads(p.read_bytes())
def save(p,obj): p.write_text(json.dumps(obj,sort_keys=True)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def manifest(w):return {str(p.relative_to(w)):sha(p) for p in w.rglob('*') if p.is_file()}
def run(l,key,wd,args,limit=60,**env):
    d=logs/l
    d.mkdir(exist_ok=True,parents=True)
    file=d/'calls'
    rows=list(map(json.loads,file.read_text().splitlines())) if file.exists() else []
    t=time.time_ns()
    rem=int(540-sum(u[2]-u[1] for u in rows)/1e9)
    assert len(rows)<65 and rem>0 and (not rows or t-rows[0][1]<(1500-limit)*1e9)
    assert not (d/(key+'.out')).exists()
    p=subprocess.run(['/usr/bin/timeout','-k','4',str(min(rem,limit)),*args],cwd=wd,
        capture_output=True,env={**os.environ,'NO_COLOR':'1',**env})
    end=time.time_ns()
    with file.open('a') as f: print(json.dumps([key,t,end,p.returncode,str(wd),list(map(str,args)),env]),file=f)
    (d/(key+'.out')).write_bytes(p.stdout)
    (d/(key+'.err')).write_bytes(p.stderr)
    print(l,key,p.returncode,round((end-t)/1e9,3),flush=True)
    return p
def scan(l,key,w,rev=None,expected=0):
    lang,name=specs[l]
    p=run(l,key,root,[tool,'deconvolute','leads',w,lang,name]+([rev] if rev else []),PATH='/absent')
    assert p.returncode==expected,(key,p.stderr[:200])
    if expected:
        assert b'stale input' in p.stderr and not p.stdout
        return
    x=json.loads(p.stdout)
    assert x['files']==manifest(w) and not x['complete']
    print(l,key,x['status'],len(x['declarations']),x['leads'],len(x['effects']),flush=True)
    return x
def arm(l,key):
    w=root/'work'/l/key
    shutil.copytree(root/'ready'/l,w)
    return w
def oracle(l):return root/'oracle'/l
def choose(l,x):
    assert x['status']=='candidate' and len(x['leads'])==1 and x['entry']
    pair=x['declarations'][0][0],x['leads'][0]
    assert list(pair)==read(oracle(l)/'answer')
    return pair
