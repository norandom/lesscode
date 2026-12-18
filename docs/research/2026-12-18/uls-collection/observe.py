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
    assert all(sha(w/k)==a==b for k,a,b,_ in rows),rows
    return rows
def crossing(w):
    node='/trial/tools/node'
    def call(*args,**env):return execute([node,*args],w,**env)
    call('/trial/tools/node_modules/typescript/bin/tsc','-p','tsconfig.esm.json',
         '--typeRoots','/trial/tools/node_modules/@types','--noEmitOnError')
    launcher='dist/esm/bin/uuid'
    handler='dist/esm/uuid-bin.js'
    shutil.copytree(w/'src/bin',w/'dist/esm/bin')
    assert sha(w/launcher)==sha(w/'src/bin/uuid')
    assert b'pass 19' in call('--test','dist/esm/test/v35.test.js')
    args=['v3','example.com','URL']
    direct=call(handler,*args)
    reply=call(launcher,*args)
    assert reply==call('--import','/kit/trace.mjs',launcher,*args,TRACE=str(w/'loads.log'))
    rows=loads(w)
    def once(path):
        result,=[a for f,_,_,a in rows if f==path]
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
def observe():
    meta=read(here/'worker.json')
    l,op,test=map(meta.get,['l','op','test'])
    a=read(here/'derive.json')
    e=meta['entry']
    files={f:sha(here/f) for f in [op,test]}
    src,t=Path(op),Path(test)
    raw,original=src.read_bytes(),t.read_bytes()
    check=checked(a,Path('reference.txt').read_text().rstrip('\n'))
    assert original.endswith(check.encode())
    code=identify(l,delimit(l,a,check))
    i=e['offset']
    env={}
    try:
        src.write_bytes(raw[:i]+e['insert'].encode()+raw[i:])
        assert sha(src)==e['after']
        t.write_bytes(original[:-len(check.encode())]+code.encode())
        observed={p:sha(Path(p)) for p in files}
        if l in ('js','ts'):
            env=dict(NODE_OPTIONS='--import=/kit/trace.mjs',TRACE=str(here/'loads.log'))
            if negative=='loaded':env['SUBSTITUTE']=op
        build,test_cmd=commands(l,test)
        if build:execute(build)
        output=execute(test_cmd,**env)
        if l in ('js','ts'):
            loaded={p:b for p,_,b,_ in loads(here)}
            for path in files:
                assert (path if l=='js' else 'dist/'+path[:-3]+'.js') in loaded,loaded
        elif l=='rs':
            exe,=re.findall(r'EXE=(\S+)',output.decode())
            loaded={str(Path(exe).relative_to(here)):sha(Path(exe))}
        else:
            loaded=dict(re.findall(r'FILE=(\S+) ([a-f0-9]{64})',output.decode()))
            expected=set(files) if l=='py' else {'classes/'+op[:-5]+'.class','classes/'+str(t.parent)+'/AmplifiedTest.class'}
            assert set(loaded)==expected and all(sha(Path(p))==h for p,h in loaded.items()),loaded
    finally:
        src.write_bytes(raw)
        t.write_bytes(original)
    events=re.findall('SITE_(?:IN|OUT)_[0-9]+|'+re.escape(e['marker']),output.decode())
    events=events[events.index('SITE_IN_0'):events.index('SITE_OUT_'+str(len(a['cases'])-1))+1]
    result=dict(run=os.environ['ULS_RUN'],side=side,files=files,plan=sha(Path('derive.json')),
        actual=terminal(output),events=events if negative!='events' else [],loaded=loaded,observed=observed)
    if l=='js':result['cross']=crossing(here/'boundary')
    return result
print(json.dumps(observe()))
