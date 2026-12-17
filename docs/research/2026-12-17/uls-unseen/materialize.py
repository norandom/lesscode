from pathlib import Path
import shutil,json,os
root=Path(os.environ['W'])
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(b)
def take(lang,origin,patterns):
    base=root/'raw'/origin
    for pattern in patterns.split():
        paths=sorted(base.glob(pattern))
        assert paths,pattern
        for path in paths:
            if path.is_file():
                dest=root/'fresh'/lang/path.relative_to(base)
                dest.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(path,dest)
def change(p,a,b):
    s=p.read_text()
    assert s.count(a)==1,(a,s.count(a))
    p.write_bytes(p.read_bytes().replace(a.encode(),b.encode()))
take('py','py','LICENSE pyproject.toml more_itertools/* tests/test_more.py')
take('js','js-src','index.js test.js license package.json')
take('ts','ts-src','LICENSE package.json tsconfig.json src/lib/*.ts src/test/queueTest.ts')
j='org/apache/commons/collections4/'
take('java','java',j+'BoundedCollection.java '+j+'queue/CircularFifoQueue.java META-INF/LICENSE.txt META-INF/NOTICE.txt META-INF/maven/*/*/pom.xml')
take('java','jtest',j+'queue/CircularFifoQueueTest.java')
take('rs','rs','src/*.rs tests/tests.rs Cargo.toml Cargo.toml.orig LICENSE*')
shutil.copytree(root/'fresh',root/'ready')
for lang in ['py','js','ts','java','rs']:
    d=root/'ready'/lang
    if lang=='py':
        test=d/'tests/test_more.py'
        op=d/'more_itertools/more.py'
        fault=('self._index + count, 0','self._index + (count or 1), 0')
        regress="""
def test_SeekableTest_edge():
    s=mi.seekable([10,20,30])
    assert next(s)==10
    s.relative_seek(0)
    value=next(s)
    print("STATE=10,"+str(value))
    assert value==20
"""
    if lang=='js':
        op=d/'index.js'
        test=d/'test.js'
        change(test,"import test from 'ava';","""import {test as check} from 'node:test';
import assert from 'node:assert/strict';
const test=(label,fn)=>check(label,()=>fn({is:assert.strictEqual,deepEqual:assert.deepStrictEqual}));""")
        fault=('const node = new Node(value);',"if (value === '') return; const node = new Node(value);")
        regress="""
test('empty payload', t=>{
    const q=new Queue();
    q.enqueue(7); q.enqueue('');
    console.log('STATE='+[q.size,q.peek()].join(','));
    t.is(q.size,2); t.is(q.dequeue(),7); t.is(q.dequeue(),'');
});
"""
    if lang=='ts':
        for f in (d/'src/lib').glob('*.ts'):
            if f.stem not in ['Queue','LinkedList','arrays','util']: f.unlink()
        test=d/'src/test/queueTest.ts'
        op=d/'src/lib/Queue.ts'
        test.write_text("""import Queue from '../lib/Queue';
import {describe,it,beforeEach} from 'node:test';
import {strict as assert} from 'node:assert';
const collections={Queue};
const expect=(value:unknown)=>({equals:(x:unknown)=>assert.equal(value,x),
    to:{deep:{equal:(x:unknown)=>assert.deepEqual(value,x)}}});
"""+test.read_text().split("from 'chai';")[1])
        fault=('this.list.removeElementAtIndex(0);','if (el !== (0 as unknown as T)) this.list.removeElementAtIndex(0);')
        regress="""
it('zero payload',()=>{
    const q=new Queue<number>();
    q.enqueue(0); q.enqueue(7);
    const v=q.dequeue();
    console.log('STATE='+[v,q.size(),q.peek()].join(','));
    assert.equal(v,0); assert.equal(q.size(),1); assert.equal(q.peek(),7);
});
"""
    if lang=='java':
        op=d/j/'queue/CircularFifoQueue.java'
        test=d/j/'queue/CircularFifoQueueTest.java'
        s=test.read_text()
        start=s.index('    public void testCircularFifoQueueCircular()')
        end=s.index('\n    }',start)+6
        test.write_text(s[:s.index('package ')]+"""// Trial adaptation of the circular test for Jupiter
package org.apache.commons.collections4.queue;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
class CircularFifoQueueTest<E> {
    @Test
"""+s[start:end]+"\n}\n")
        fault=('if (null == element) {','if (null == element) { if (isAtFullCapacity()) remove();')
        regress="""
class RetentionTest {
    @Test void rejection() {
        var q = new CircularFifoQueue<String>(2);
        q.add("A"); q.add("B");
        assertThrows(NullPointerException.class, () -> q.add(null));
        System.out.println("STATE=null,"+q.size()+","+q.peek());
        assertEquals(2,q.size()); assertEquals("A",q.peek());
    }
}
"""
    if lang=='rs':
        op=d/'src/array_string.rs'
        test=d/'tests/tests.rs'
        s=test.read_text()
        start=s.index('#[cfg(feature="std")]\n#[test]\nfn test_string()')
        test.write_text('use arrayvec::ArrayString;\nuse std::collections::HashMap;\n'+s[start:s.index('\n}\n',start)+3])
        put(d/'Cargo.toml','[package]\nname="arrayvec"\nversion="0.7.6"\nedition="2018"\n[features]\ndefault=["std"]\nstd=[]\nserde=[]\nzeroize=[]\nborsh=[]\n')
        put(d/'Cargo.lock','# Trial with std and no optional dependencies\nversion = 4\n\n[[package]]\nname = "arrayvec"\nversion = "0.7.6"\n')
        fault=('return Err(CapacityError::new(s));','self.clear(); return Err(CapacityError::new(s));')
        regress="""
#[test]
fn keep_prefix(){
    let mut s=ArrayString::<2>::new();
    s.try_push_str("a").unwrap();
    let result=s.try_push_str("bc");
    let e=result.unwrap_err();
    println!("STATE={},{}",e.element(),s.len());
    assert_eq!(&s[..],"a");
}
"""
    assert op.read_text().count(fault[0])==1,(lang,fault)
    put(root/'oracle'/lang/'extra',regress)
    put(root/'oracle'/lang/'change',json.dumps(fault))
    put(root/'oracle'/lang/'answer',json.dumps([str(p.relative_to(d)) for p in (op,test)]))
