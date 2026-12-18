from pathlib import Path
import json,os,subprocess,hashlib
w,k,v=[Path(os.environ[s]) for s in ('W','K','V')]
kit=w/'kit'
def put(name,text): (kit/name).write_text(text)
s=(v/'observe.py').read_text().split('def observe():')[0]
s=s.replace('for k,a,b,_ in rows','for k,a,b,_,identity,proc in rows if identity==tag')
s=s.replace('rows=loads(w)',"""rows=loads(w)
    assert len({proc for f,d,b,args,t,proc in rows})==1 and all(t==tag for f,d,b,args,t,proc in rows)""")
s=s.replace('for f,_,_,a in rows','for f,_,_,a,_,_ in rows')
s=s.replace("    node='/trial/tools/node'", """    os.environ.pop('NODE_TEST_CONTEXT',None)
    (w/'loads.log').unlink(missing_ok=True)
    node='/trial/tools/node'""")
s=s.replace("w/'dist/esm/bin')","w/'dist/esm/bin',dirs_exist_ok=True)")
put('observe.py',s+(k/'inprocess.py').read_text())
put('trace.mjs',(v/'trace.mjs').read_text().replace('process.argv.slice(2)]','process.argv.slice(2),process.env.ULS_TAG,process.pid]'))
runner=(Path(os.environ['Q'])/'runner.sh').read_text().replace('case "$lang" in','''if [ -n "${ULS_TAG:-}" ] && [ "$action" = tests ];then
    if [ "$lang" = js ] || [ "$lang" = ts ];then
        export NODE_OPTIONS=--import=/kit/trace.mjs TRACE=$PWD/loads.log
        rm -f -- "$TRACE"
        if [ "$ULS_SIDE" = step ] && [ "${CHALLENGE:-}" = loaded ];then
            if [ "$lang" = ts ];then export SUBSTITUTE=dist/src/lib/Queue.js
            else export SUBSTITUTE=index.js;fi
        fi
    fi
fi
case "$lang" in''')
put('runner.sh',runner)
put('common.py',(kit/'common.py').read_text().replace('720-sum','900-sum').replace('1800-limit','2100-limit'))
support=['observe.py','runner.sh','trace.mjs','controls.py','measure.py','common.py']
adapter=hashlib.sha256(b''.join((kit/s).read_bytes() for s in support)).hexdigest()
pins={}
for d in sorted((w/'prior/logs').iterdir()):
    if not (d/'declaration').exists():continue
    dest=w/'origins'/d.name
    subprocess.run(['git','clone','-qb','main',d/'history.bundle',dest],check=True)
    doc=json.loads((d/'declaration').read_bytes())
    raw=subprocess.check_output(['git','ls-tree','-r',doc['base']],cwd=dest,text=True)
    tree={row.split('\t')[1]:row.split('\t')[0].split()[2] for row in raw.splitlines()}
    doc['base']=None
    doc['observation_v1']['invocation']=True
    doc['observation_v1']['worker']['adapter']=adapter
    pins[doc['language']]=dict(doc=doc,tree=tree)
assert len(pins)==5
put('review.json',json.dumps(pins,sort_keys=True)+'\n')
s=(v/'live.py').read_text().split('def main():')[0]
s=s.replace("def check(key):","def check(key,**env):").replace('limit=240','limit=300,**env')
s=s.replace('select_run=True,worker=rule','select_run=True,worker=rule,invocation=True')
put('live.py',s+(k/'exercise.py').read_text())
