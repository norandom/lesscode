from controls import delimit
from measure import *
here=Path.cwd()
side=os.environ['ULS_SIDE']
negative=os.environ.get('CHALLENGE') if side=='step' else None
def execute(cmd,w=here,**env):
    p=subprocess.run(cmd,cwd=w,capture_output=True,env={**os.environ,**env})
    if p.returncode:raise RuntimeError([cmd,p.returncode,p.stdout[-300:],p.stderr[-450:]])
    return p.stdout+p.stderr
def loads(w):
    rows=list(map(json.loads,(w/'loads.log').read_text().splitlines()))
    assert all(sha(w/k)==a==b for k,a,b,_,identity,proc in rows if identity==tag),rows
    return rows
def crossing(w):
    os.environ.pop('NODE_TEST_CONTEXT',None)
    (w/'loads.log').unlink(missing_ok=True)
    node='/trial/tools/node'
    def call(*args,**env):return execute([node,*args],w,**env)
    call('/trial/tools/node_modules/typescript/bin/tsc','-p','tsconfig.esm.json',
         '--typeRoots','/trial/tools/node_modules/@types','--noEmitOnError')
    launcher='dist/esm/bin/uuid'
    handler='dist/esm/uuid-bin.js'
    shutil.copytree(w/'src/bin',w/'dist/esm/bin',dirs_exist_ok=True)
    assert sha(w/launcher)==sha(w/'src/bin/uuid')
    assert b'pass 19' in call('--test','dist/esm/test/v35.test.js')
    args=['v3','example.com','URL']
    direct=call(handler,*args)
    reply=call(launcher,*args)
    assert reply==call('--import','/kit/trace.mjs',launcher,*args,TRACE=str(w/'loads.log'))
    rows=loads(w)
    assert len({proc for f,d,b,args,t,proc in rows})==1 and all(t==tag for f,d,b,args,t,proc in rows)
    def once(path):
        result,=[a for f,_,_,a,_,_ in rows if f==path]
        return result
    return dict(observed=[once(launcher),once(handler),direct.decode(),reply.decode()],
        loads=rows,inputs={k:sha(w/k) for k in ['src/bin/uuid','src/uuid-bin.ts','tsconfig.esm.json']})
def identify(l,code):
    if l=='rs':
        code=code.replace('fn amplified() {','fn amplified() { ::std::eprintln!("EXE={}",::std::env::current_exe().unwrap().display());')
    if l=='py':
        code=code.replace('    __uls = []',"""    import sys, pathlib, hashlib
    for m in (__file__,sys.modules[mi.seekable.__module__].__file__):
        p = pathlib.Path(m).resolve()
        print('FILE='+str(p.relative_to(pathlib.Path.cwd()))+' '+hashlib.sha256(p.read_bytes()).hexdigest())
    __uls = []""")
    if l=='java':
        code=code.replace('amplified(){','''amplified() throws Exception {
for (Class<?> c : new Class[]{AmplifiedTest.class,CircularFifoQueue.class}) {
 String f=c.getName().replace('.','/')+".class";
 try (var stream=c.getResourceAsStream("/"+f)) {
  String hash=java.util.HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(stream.readAllBytes()));
  System.err.println("FILE=classes/"+f+" "+hash);
 }
}''')
    return code
tag=os.environ['ULS_TAG']
meta=read(here/'worker.json')
l,op,test=map(meta.get,['l','op','test'])
a=read(here/'derive.json')
e=meta['entry']
marker=e['marker']
src,t=Path(op),Path(test)
backup=here/'.trial-inputs'
def stamp(kind):
    if l=='rs':return '::std::eprintln!("'+kind+'={}:{}",::std::env::var("ULS_TAG").unwrap(),::std::process::id());'
    if l=='py':return "print('"+kind+"='+__import__('os').environ['ULS_TAG']+':'+str(__import__('os').getpid()),file=__import__('sys').stderr)"
    if l=='java':return 'java.lang.System.err.println("'+kind+'="+System.getenv("ULS_TAG")+":"+ProcessHandle.current().pid());'
    return 'console.error("'+kind+'="+process.env.ULS_TAG+":"+process.pid);'
def prepare():
    backup.mkdir()
    raw,original=src.read_bytes(),t.read_bytes()
    (backup/'op').write_bytes(raw)
    (backup/'test').write_bytes(original)
    check=checked(a,Path('reference.txt').read_text().rstrip('\n'))
    assert original.endswith(check.encode())
    code=identify(l,delimit(l,a,check))
    if l=='java':
        expected=Path('reference.txt').read_text().rstrip('\n').split('|')[:-1]
        count=[0]
        def compare_before_state(match):
            i=count[0]
            count[0]+=1
            outcome=expected[i].split('/')[0]+'/'
            return ('if(!__uls.substring(__uls.lastIndexOf("|")+1).equals('+
                    json.dumps(outcome)+'))throw new java.lang.AssertionError('+
                    json.dumps('operation outcome differs in case '+str(i))+');'+match.group())
        code,n=re.subn(r'__uls\+=java\.lang\.String\.valueOf',compare_before_state,code)
        assert n==len(expected)==len(a['cases'])
    line=code.rindex('\n',0,code.index('SITE_IN_0'))+1
    extra=('    ' if l=='py' else '')+stamp('BEGIN')+'\n'
    if l=='js':
        code="import {execFileSync as __trigger} from 'node:child_process';\n"+code[:line]+extra+"""
__trigger('/usr/bin/python3',['-B','/kit/observe.py','boundary'],{env:{...process.env,NODE_OPTIONS:'',TEST_PID:String(process.pid)}});
"""+code[line:]
    else:code=code[:line]+extra+code[line:]
    insert=stamp('HIT')+('\n        ' if l=='py' else '')
    if negative=='interference':code=code.replace("'AMP>'+__uls","'AMP>changed'+__uls")
    i=e['offset']
    src.write_bytes(raw[:i]+insert.encode()+raw[i:])
    t.write_bytes(original[:-len(check.encode())]+code.encode())
def finish():
    snapshot={p:sha(Path(p)) for p in [op,test]}
    src.write_bytes((backup/'op').read_bytes())
    t.write_bytes((backup/'test').read_bytes())
    for name in ['op','test']:(backup/name).unlink()
    backup.rmdir()
    plain,out=read(here/'.observed')
    def state(text):
        value,=re.findall(r'^AMP>(.*?)<END\r?$',text,re.M)
        return value
    def load_events():
        file=here/'loads.log'
        rows=list(map(json.loads,file.read_text().splitlines()))
        file.unlink()
        actual={}
        for p,disk,b,_,identity,proc in rows:
            assert identity==tag and proc==pid and sha(Path(p))==disk==b,(p,disk,b,identity,proc)
            actual[p]=b
        return actual
    pid,=map(int,re.findall('BEGIN='+tag+r':(\d+)',out))
    events=re.findall(r'SITE_(?:IN|OUT)_\d+|HIT=[a-f0-9]+-[a-z]+-[a-z]+-\d+:\d+',out)
    events=events[events.index('SITE_IN_0'):events.index('SITE_OUT_'+str(len(a['cases'])-1))+1]
    events=[marker if s=='HIT='+tag+':'+str(pid) else s for s in events]
    if l in ('js','ts'):
        # The JS loader saw the temporary probe bytes before source restoration.
        file=here/'loads.log'
        if l=='js':
            rows=list(map(json.loads,file.read_text().splitlines()))
            file.unlink()
            assert all(pid==proc and identity==tag and snapshot[p]==disk==b for p,disk,b,_,identity,proc in rows),rows
            loaded={p:b for p,_,b,_,_,_ in rows}
        else:loaded=load_events()
        for path in [op,test]:assert (path if l=='js' else 'dist/'+path[:-3]+'.js') in loaded,loaded
    elif l=='rs':
        exe,=re.findall(r'EXE=(\S+)',out)
        loaded={str(Path(exe).relative_to(here)):sha(Path(exe))}
    else:
        loaded=dict(re.findall(r'FILE=(\S+) ([a-f0-9]{64})',out))
        expected={op,test} if l=='py' else {'classes/'+op[:-5]+'.class','classes/'+str(t.parent)+'/AmplifiedTest.class'}
        assert set(loaded)==expected and all((snapshot[p] if l=='py' else sha(Path(p)))==h for p,h in loaded.items()),loaded
    result=dict(id=tag,pid=pid,files={p:sha(Path(p)) for p in [op,test]},plan=sha(Path('derive.json')),
        actual=state(out),plain=state(plain),events=events if negative!='events' else [],loaded=loaded,observed=snapshot)
    if l=='js':
        cross=read(here/'cross.json')
        assert cross['tag']==tag and cross['parent']==pid
        result['cross']=cross
    print(json.dumps(result))
if sys.argv[1]=='prepare':prepare()
elif sys.argv[1]=='finish':finish()
else:
    assert os.getppid()==int(os.environ['TEST_PID'])
    cross=crossing(here/'boundary')
    cross.update(tag=tag,parent=os.getppid())
    save(here/'cross.json',cross)
