"""Separate, synthetic launcher contracts only."""
import os,sys,subprocess,tempfile,shutil,json
from pathlib import Path as P
from validators import mocha,junit,origin,loaded
here=P(__file__).parent

def refuse(f,*args):
    try:f(*args)
    except (ValueError,KeyError):return
    raise AssertionError('accepted incorrect evidence')

def fixture(k,broken):
    with tempfile.TemporaryDirectory(dir='/trial') as d:
        path=P(d)
        for f in ['probe.py','validators.py']:shutil.copy(here/f,path/f)
        (path/'.kiro').mkdir()
        if k=='java':
            src='CircularFifoQueue.java'
            test='CircularFifoQueueTest.java'
            (path/'tests/data').mkdir(parents=True)
            package='package org.apache.commons.collections4.queue;\n'
            (path/src).write_text(package+"""public class CircularFifoQueue<T> extends java.util.ArrayList<T> {
             public CircularFifoQueue(){super();} public CircularFifoQueue(int n){super(n);}
             public boolean add(T x){return super.add(java.util.Objects.requireNonNull(x));}
            }""")
            (path/test).write_text(package+"""public class CircularFifoQueueTest extends junit.framework.TestCase {
             public void testRemoveError1(){ assertTrue(new CircularFifoQueue<Integer>().isEmpty()); }
             """+''.join('public void test%d(){assertTrue(%s);}\n'%(i,'false' if broken and i<2 else 'true') for i in range(51))+'}')
        else:
            src='src/lib/Queue.ts'
            test='src/test/queueTest.ts'
            for folder in ['src/lib','src/test','examples']:(path/folder).mkdir(parents=True)
            shutil.copy(here.parent/'uls-native-route/loads.cjs',path)
            (path/'package.json').write_text('{}')
            (path/'tsconfig.json').write_text('{"compilerOptions":{"module":"commonjs","target":"es5","outDir":"dist","sourceMap":true}}')
            (path/src).write_text("""export default class Queue {
                a:string[]=[]; enqueue(x:string){this.a.push(x);}
                size(){return this.a.length;}
                dequeue(){
                  return this.a.shift();
                }
            }""")
            (path/test).write_text("""import Queue from '../lib/Queue';
import {expect} from 'chai';
describe('Queue',function(){
it('Enqueues',function(){const q=new Queue();q.enqueue('test');expect(q.dequeue()).equals('test');});
"""+''.join("it('case%d',function(){expect(0).equals(%s);});\n"%(i,int(broken and i<3)) for i in range(5))+"});\nit('sentinel removal',function(){expect(0).equals(0);});\n")
        (path/'.kiro/observers.json').write_text(json.dumps([dict(sources=[src],build_inputs=[])]))
        (path/'review.json').write_text(json.dumps(dict(source=src,test=test,entry='fixture',provider='add' if k=='java' else 'dequeue',input='uls')))
        p=subprocess.run(['/usr/bin/python3','probe.py',k],env=dict(os.environ,DIRECT='1',PROOF_DIR=d),capture_output=True,cwd=path)
        assert p.returncode==int(broken),(p.returncode,p.stdout[-400:],p.stderr[-450:])
        state,proof=json.loads(p.stdout.split(b'WORKER ')[1])
        work=path/proof['worker']
        report=(work/'test.out').read_text()
        assert state['states']==([1,'NullPointerException',1] if k=='java' else [['uls',0],'Error',0])
        if k=='java':
            log=(work/'classes').read_text()
            cls=next(iter(proof['origins']))
            location=P(proof['dir'])
            refuse(origin,log,cls,path)
            refuse(origin,log+log,cls,location)
            refuse(origin,log,'Absent',location)
            refuse(origin,log.replace('file:/','file://other/'),cls,location)
            refuse(junit,p.returncode,report.replace('START testRemoveError1','START other'),52,False)
        else:
            code=proof['test_exit']
            assert code==(3 if broken else 0)
            refuse(mocha,1,report,proof['tests'])
            refuse(mocha,code,report,proof['tests'][:-1])
            refuse(mocha,code,'{}',proof['tests'])
            refuse(loaded,[],proof['artifacts'])
            refuse(loaded,proof['loaded'],['wrong','other'])
        print(k,broken,proof['test_exit'],state['exit'],len(proof['tests']),flush=True)
def test_java():
    for fail in [False,True]:fixture('java',fail)
def test_typescript():
    for fail in [False,True]:fixture('ts',fail)
