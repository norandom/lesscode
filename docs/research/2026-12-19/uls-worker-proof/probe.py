"""Project launcher. Record raw evidence separately from the ordered state report."""
import os,sys,hashlib,json,uuid,tempfile,shutil,subprocess,re,traceback
from pathlib import Path as P
from validators import origin,junit,mocha,loaded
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
proof={'source':before[0],'test':before[1],'worker':id}
raw=P(env['PROOF_DIR'])/id
raw.mkdir(parents=True)
def run(stage,*a,cwd=base):
    p=subprocess.run(a,cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=125)
    (raw/(stage+'.out')).write_bytes(p.stdout)
    (raw/(stage+'.err')).write_bytes(p.stderr)
    proof[stage+'_exit']=p.returncode
    return p.returncode,p.stdout.decode()
def compile_ok(code):
    if code and re.search(r'(error TS[0-9]+:|error: )',(raw/'compile.err').read_text()+(raw/'compile.out').read_text()):
        sys.exit(92)
    assert code==0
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
def node():
    binary=rt/'node'
    deps=P('/trial/ts-deps/node_modules')
    (tmp/'node_modules').symlink_to(deps)
    for folder in ['src','examples']:shutil.copytree(folder,tmp/folder)
    for f in ['tsconfig.json','package.json']:(tmp/f).write_bytes(P(f).read_bytes())
    status,log=run('compile',binary,deps/'typescript/bin/tsc','--listFiles',cwd=tmp)
    compile_ok(status)
    names=['dist/lib/Queue.js','dist/test/queueTest.js']
    proof['mappings']={}
    for f in review['sources']+[test]:
        emit=tmp/'dist'/P(f).relative_to('src').with_suffix('.js')
        mapping=emit.with_suffix('.js.map')
        shutil.copy(mapping,raw/(mapping.name))
        m=load(mapping)
        assert len(m['sources'])==1 and emit.parent.joinpath(m['sources'][0]).resolve()==tmp/f
        assert sha(tmp/f)==sha(f)
        proof['mappings'][f]=[sha(f),sha(emit),sha(mapping)]
    proof['artifacts']=[sha(tmp/n) for n in names]
    env.update(NODE_OPTIONS='--require='+str(base/'loads.cjs'),LOADS=str(raw/'loads'),NAMES=json.dumps(names),OP=contract['provider'])
    code,out=run('test',binary,deps/'mocha/bin/_mocha',names[1],'--reporter','json',cwd=tmp)
    del env['NODE_OPTIONS']
    expected=['Queue '+x for x in re.findall(r"^\s*it\('([^']+)'",P(test).read_text(),re.M)]
    if 'Queue sentinel removal' in expected:
        expected.remove('Queue sentinel removal')
        # Mocha 3.5.3 prefixes the root suite's empty name plus a space.
        expected.append(' sentinel removal')
    assert len(expected)==6+int(' sentinel removal' in expected) and 'Queue Enqueues' in expected
    status,proof['tests'],proof['failures']=mocha(code,out,expected)
    rows=[json.loads(v) for v in (raw/'loads').read_text().splitlines()]
    loaded(rows,proof['artifacts'])
    proof['loaded']=rows[:5]
    ordinary(status)
    (tmp/'trace.cjs').write_text("""const Queue=require('./dist/lib/Queue.js').default;
class Alternate extends Queue {dequeue(){return this.peek()}}
const q=new (process.env.OTHER ? Alternate:Queue)();
q.enqueue('uls');
let before,err;
try {before=[q.dequeue(),q.size()];throw new Error('caller')}
catch(e){err=e.name}
console.log(JSON.stringify([before,err,q.size()]));
""")
    code,state=run('probe',binary,'trace.cjs',cwd=tmp)
    assert code==0 and [sha(tmp/n) for n in names]==proof['artifacts']
    return finish(status,json.loads(state))
def java():
    q="org.apache.commons.collections4.queue.CircularFifoQueue"
    cp=':'.join(str(rt/f) for f in ('junit-4.12.jar','hamcrest-core-1.3.jar'))
    packages=review['sources']+[test]+[f for f in review['build_inputs'] if f.endswith('.java')]
    (tmp/'Trace.java').write_text(r"""import org.apache.commons.collections4.queue.CircularFifoQueue;
import org.junit.runner.*;
import org.junit.runner.notification.*;
class Trace extends RunListener {
 public void testStarted(Description d){System.out.println("START "+d.getMethodName());}
 public void testFinished(Description d){System.out.println("END "+d.getMethodName());}
 public void testFailure(Failure f){System.out.println("FAIL "+f.getDescription().getMethodName());System.err.println(f.getTrace());}
 static class Other extends CircularFifoQueue<String> {public boolean add(String s){return s==null?super.add(s):true;}}
 public static void main(String[] args) throws Exception {
    if(args.length>0){
        JUnitCore core=new JUnitCore();core.addListener(new Trace());
        Result r=core.run(Class.forName(args[0]));
        System.out.printf("SUMMARY %d %d %d%n",r.getRunCount(),r.getFailureCount(),r.getIgnoreCount());
        System.exit(r.wasSuccessful()?0:1);
    }
    CircularFifoQueue<String> q=System.getenv("OTHER")==null?new CircularFifoQueue<>(5):new Other();
    q.add("uls");int before=q.size();
    String error="none";
    try{q.add(null);}catch(RuntimeException e){error=e.getClass().getSimpleName();}
    System.out.printf("[%d,\"%s\",%d]",before,error,q.size());
 }
}""")
    code,_=run('compile',rt/'jdk/bin/javac','-cp',cp,'-d',tmp,*packages,tmp/'Trace.java')
    compile_ok(code)
    resource=tmp/'src/test/resources'
    resource.mkdir(parents=True)
    (resource/'data').symlink_to(base/'tests/data')
    cmd=[rt/'jdk/bin/java','-Xmx256m','-cp',str(tmp)+':'+cp]
    proof['classes']={c:sha(tmp/(c.replace('.','/')+'.class')) for c in (q,q+'Test')}
    status,out=run('test',*cmd,'-Xlog:class+load=info:file='+str(raw/'classes'),'Trace',q+'Test',cwd=tmp)
    entries=(raw/'classes').read_text()
    proof['origins']={c:origin(entries,c,tmp) for c in proof['classes']}
    proof['tests'],proof['failures']=junit(status,out,52,'testSentinel(' in P(test).read_text())
    for c,h in proof['classes'].items():assert h==sha(tmp/(c.replace('.','/')+'.class'))
    ordinary(status)
    code,state=run('probe',*cmd,'Trace',cwd=tmp)
    assert code==0
    return finish(status,json.loads(state))
try:
    with tempfile.TemporaryDirectory(dir='/repo' if k=='ts' else '/trial') as d:
        tmp=P(d)
        proof['dir']=d
        sys.exit({'ts':node,'java':java}[k]())
except Exception:
    traceback.print_exc()
    sys.exit(91)
finally:
    (raw/'proof.json').write_text(json.dumps(proof))
