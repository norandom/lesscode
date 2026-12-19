"""Reviewed project commands and observable caller state. No oracle or verdict input."""
import os,sys,hashlib,json,uuid,tempfile,shutil,subprocess,re,traceback
from pathlib import Path as P
assert __debug__
k=sys.argv[1]
env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1")
id=uuid.uuid4().hex
base=P.cwd()
rt=P('/trial/rt')
def sha(p):return hashlib.sha256(P(p).read_bytes()).hexdigest()
def load(p):return json.loads(P(p).read_bytes())
contract=load('review.json')
src,test=contract['source'],contract['test']
before=[sha(src),sha(test)]
review=load('.kiro/observers.json')[0]
proof={}
def run(*a,check=True,cwd=base):
    p=subprocess.run(a,cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=140)
    out=p.stdout.decode(errors='replace')
    if p.returncode:
        print(out[-2600:],flush=True)
        if check:raise ValueError((a,p.returncode))
    return p.returncode,out
def ordinary(status):
    if 'LESSCODE_EVENTS' not in env and 'DIRECT' not in env:
        assert before==[sha(src),sha(test)]
        print('WORKER '+json.dumps(proof))
        sys.exit(status)
def finish(status,states):
    assert before==[sha(src),sha(test)]
    report=dict(attempt=env.get('LESSCODE_ATTEMPT',id),worker=id,entry=contract['entry'],
        loaded=[src,sha(src)],test=[test,sha(test)],provider=contract['provider'],input=contract['input'],
        initial="fresh",states=states,exit=status)
    if 'LESSCODE_EVENTS' in env:
        with open(env['LESSCODE_EVENTS'],'a') as f:print(json.dumps(report),file=f)
    print("WORKER",json.dumps([report,proof]),flush=True)
    return status
def py():
    env.update(PYTHONPATH='/trial/rt/pip:.',TRACEFILE=str(tmp/'trace'))
    status,out=run('/usr/bin/python3','-m','pytest','-q','-n','2','-p','no:cacheprovider','-p','traceworker',test,'-k','test_relative_seek',check=False)
    assert status in (0,1) and ('passed' in out or 'failed' in out)
    rows=[json.loads(line) for line in (tmp/'trace').read_text().splitlines()]
    assert any(r[:3]==[3370,*before] for r in rows),rows[:3]
    proof['test']=rows[0]
    ordinary(status)
    sys.path.insert(0,str(base))
    import more_itertools as mi
    assert P(mi.seekable.relative_seek.__code__.co_filename).resolve()==base/src
    class Alternate(mi.seekable):
        def relative_seek(self,n):self.seek(0)
    s=(Alternate if env.get('OTHER') else mi.seekable)([0,1])
    try:
        s.relative_seek(1)
        pre=[s._index,list(s._cache)]
        raise LookupError('caller')
    except LookupError as e:err=type(e).__name__
    return finish(status,[pre,err,next(s,None)])
def node():
    js=k=='js'
    binary=rt/'node'
    deps=P('/trial/'+k+'-deps/node_modules')
    (tmp/'node_modules').symlink_to(deps)
    if js:
        # Keep the distribution package and original test together.
        for f in [src,test,'package.json']:(tmp/f).write_bytes(P(f).read_bytes())
        call=[deps/'ava/cli.js',test,'--match=.enqueue()','--match=undefined occupancy']
        names=[src,test]
    else:
        for folder in ['src','examples']:
            shutil.copytree(folder,tmp/folder)
        for f in ['tsconfig.json','package.json']:(tmp/f).write_bytes(P(f).read_bytes())
        status,log=run(binary,deps/'typescript/bin/tsc','--listFiles',cwd=tmp,check=False)
        if status and 'error TS' in log:sys.exit(92)
        assert not status
        names=['dist/lib/Queue.js','dist/test/queueTest.js']
        call=[deps/'mocha/bin/_mocha',names[1]]
        for f,n in zip([src,test],names):
            m=load(tmp/(n+'.map'))
            assert (tmp/n).parent.joinpath(m['sources'][0]).resolve()==tmp/f
    tools=[tmp/f for f in names]
    assert [sha(tmp/src),sha(tmp/test)]==before
    proof['artifacts']=[sha(x) for x in tools]
    env.update(NODE_OPTIONS='--require='+str(base/'loads.cjs'),LOADS=str(tmp/'loads'),NAMES=json.dumps(names),OP=contract['provider'])
    status,out=run(binary,*call,check=False,cwd=tmp)
    del env['NODE_OPTIONS']
    assert status in (0,1) and (('passed' in out or 'failed' in out) if js else ('passing' in out or 'failing' in out)),out[-400:]
    loads=[json.loads(v) for v in (tmp/'loads').read_text().splitlines()]
    proof['loaded']=loads[:5]
    assert any(row[:2]==proof['artifacts'] for row in loads),loads[:4]
    ordinary(status)
    probe="""import Queue from './index.js';
class Alternate extends Queue {enqueue(v) {}}
const q = new (process.env.OTHER ? Alternate : Queue)();
let before,err;
try {q.enqueue(undefined); before=[Array.from(q).length,q.size];throw new Error('caller')}
catch(e){err=e.name}
console.log(JSON.stringify([before,err,Array.from(q).length]));
""" if js else """const Queue=require('./dist/lib/Queue.js').default;
class Alternate extends Queue {dequeue(){return this.peek()}}
const q=new (process.env.OTHER ? Alternate:Queue)();
q.enqueue('uls');
let before,err;
try {before=[q.dequeue(),q.size()];throw new Error('caller')}
catch(e){err=e.name}
console.log(JSON.stringify([before,err,q.size()]));
"""
    f='trace.mjs' if js else 'trace.cjs'
    (tmp/f).write_text(probe)
    states=json.loads(run(binary,f,cwd=tmp)[1])
    assert [sha(x) for x in tools]==proof['artifacts']
    return finish(status,states)
def java():
    q="org.apache.commons.collections4.queue.CircularFifoQueue"
    cp=':'.join(str(rt/f) for f in ('junit-4.12.jar','hamcrest-core-1.3.jar'))
    packages=review['sources']+[test]+[f for f in review['build_inputs'] if f.endswith('.java')]
    (tmp/'Trace.java').write_text("""import org.apache.commons.collections4.queue.CircularFifoQueue;
class Trace {
 static class Other extends CircularFifoQueue<String> {public boolean add(String s){return s==null?super.add(s):true;}}
 public static void main(String[] args) {
    CircularFifoQueue<String> q=System.getenv("OTHER")==null?new CircularFifoQueue<>(5):new Other();
    q.add("uls");int before=q.size();
    String error="none";
    try{q.add(null);}catch(RuntimeException e){error=e.getClass().getSimpleName();}
    System.out.printf("[%d,\\"%s\\",%d]",before,error,q.size());
 }
}""")
    code,log=run(rt/'jdk/bin/javac','-cp',cp,'-d',tmp,*packages,tmp/'Trace.java',check=False)
    if code and 'error:' in log:sys.exit(92)
    assert not code
    resource=tmp/'src/test/resources'
    resource.mkdir(parents=True)
    (resource/'data').symlink_to(base/'tests/data')
    cmd=[rt/'jdk/bin/java','-Xmx256m','-cp',str(tmp)+':'+cp]
    status,out=run(*cmd,'-Xlog:class+load=info:file=classes','org.junit.runner.JUnitCore',q+'Test',cwd=tmp,check=False)
    assert status in (0,1) and ('OK (' in out or 'Tests run:' in out),out[-300:]
    entries=(tmp/'classes').read_text()
    for c in (q,q+'Test'):
        assert c+" source: "+tmp.as_uri()+'/' in entries,c
        proof[c]=sha(tmp/(c.replace('.','/')+'.class'))
    proof['suite']=out.strip().splitlines()[-1]
    ordinary(status)
    states=json.loads(run(*cmd,'Trace',cwd=tmp)[1])
    return finish(status,states)
def rust():
    body=P(src).read_text().split("pub fn try_push_str<'a>",1)[1].split('Ok(())',1)[0]
    # The negated check returns Err on the first fitting write. Both selected tests
    # must unwrap that result before attempting an over-capacity write.
    guard=body.split("unsafe")[0]
    negate='if !(s.len() > self.capacity() - self.len()) {' in guard
    if negate:
        assert 'LESSCODE_EVENTS' not in env and 'DIRECT' not in env
        blocks=P(test).read_text()
        assert 's.try_push_str(text).unwrap();' in blocks.split('fn test_string() {')[1].split('assert_eq!')[0]
        if 'fn uls_regression(' in blocks:
            assert 'check.try_push_str("hello world").unwrap();' in blocks.split('fn uls_regression(')[1].split('let mut s=')[0]
    else:
        assert re.search(r'if s.len\(\) >=? self.capacity\(\) - self.len\(\) \{.*return Err',guard,re.S)
    env.update(RUSTFLAGS='-Dunused-variables',CARGO_TARGET_DIR='/trial/rt/rs-target',CARGO_PROFILE_DEV_OPT_LEVEL='0',CARGO_INCREMENTAL='0',CARGO_BUILD_JOBS='3')
    for f in review['sources']+[test,'Cargo.toml','Cargo.lock']:
        (tmp/f).parent.mkdir(exist_ok=True,parents=True)
        (tmp/f).write_bytes(P(f).read_bytes())
    # Cargo reads all declared target paths during metadata.
    for d in ['tests','benches']:
        shutil.copytree(d,tmp/d,dirs_exist_ok=True)
    # Every variant must build with the same strict compiler flags.
    code,log=run('cargo','check','--lib','--offline','--locked',cwd=tmp,check=False)
    if code and 'error: unused variable:' in log and 'could not compile' in log:
        print("compiler refused unused variable",flush=True)
        sys.exit(92)
    assert not code
    assert 'ptr::copy_nonoverlapping(src, dst, s.len());' in body,"copy removed"
    cmd=['cargo','nextest','run','--locked','--offline','--test','tests','-E']
    status,out=run(*cmd,'test(=test_string) | test(=uls_regression)',cwd=tmp,check=False)
    assert status in (0,100) and re.search(r'(?:PASS|FAIL).* test_string\b',out),out[-500:]
    count=1+int('fn uls_regression(' in P(test).read_text())
    assert re.search(str(count)+r' tests? run:',out),out[-240:]
    binary,=[f for f in (rt/'rs-target/debug/deps').glob('tests-*') if f.is_file() and os.access(f,os.X_OK)]
    proof['binary']=sha(binary)
    proof['run']=out.strip().splitlines()[-1]
    rlib,=[f for f in (rt/'rs-target/debug/deps').glob('libarrayvec-*.rlib')]
    proof['library']=sha(rlib)
    if negate:assert status==100
    ordinary(1 if status else 0)
    trace=tmp/'trace.rs'
    trace.write_text(r"""use arrayvec::ArrayString;
fn alternate(s:&mut ArrayString<2>)->bool {s.push('x'); true}
fn main(){
 let mut s=ArrayString::<2>::new();
 let failed=if std::env::var_os("OTHER").is_some(){alternate(&mut s)}else{s.try_push_str("uls").is_err()};
 println!(r#"[{},"{}",{}]"#,s.len(),if failed{"CapacityError"}else{"ok"},s.as_str().chars().count());
}""")
    run('rustc','--edition=2018',trace,'-L',rlib.parent,'--extern','arrayvec='+str(rlib),'-o',tmp/'trace',cwd=tmp)
    states=json.loads(run(tmp/'trace',cwd=tmp)[1])
    return finish(1 if status else 0,states)
try:
    with tempfile.TemporaryDirectory(dir='/repo' if k=='ts' else '/trial') as d:
        tmp=P(d)
        sys.exit({'py':py,'js':node,'ts':node,'java':java,'rs':rust}[k]())
except Exception:
    traceback.print_exc()
    sys.exit(91)
