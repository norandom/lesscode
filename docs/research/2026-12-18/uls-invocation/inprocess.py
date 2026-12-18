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
