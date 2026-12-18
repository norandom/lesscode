from controls import check_intervals,delimit
from resume import verify_java
from measure import *
def verify_binding(l,x,a,d,state,src,original,op,test,rc,output,value,fault):
    b=a['binding']
    r=b['selected']
    assert b['dispatch']=='unverified' and r['basis']=='constructor name' and r['receiver']==a['receiver']
    assert r['constructors']==[b['owner']['name']] and r in b['uses']
    assert len(r['writes'])==1 and r['writes'][0][0]<r['site'][0]<a['read_line']
    assert [row['site'] for row in b['uses']]==[hit[1] for hit in x['hits'] if hit[0]==test]
    assert b['owner']['file']==op
    assert x['declarations'][0][1][0] in range(b['owner']['span'][0],b['owner']['span'][2]+1)
    assert a['site']==[test,r['site'][0]]
    assert read(d/'before.out')['gap']=='receiver reassigned'
    assert read(d/'after.out')['gap']=='receiver changed before read'
    assert len(read(d/'before.out')['binding']['selected']['writes'])>1
    assert a['code']==read(d/'moved.out')['code']
    assert read(d/'renamed.out')['binding']['selected']['constructors']==r['constructors']
    def check(key,plan,client):
        assert rc[key]==0 and value(l,key)==state
        e=x['entry']
        i=e['offset']
        edited=src[:i]+e['insert'].encode()+src[i:]
        code=delimit(l,plan,checked(plan,state))
        digest=lambda s:hashlib.sha256(s).hexdigest()
        assert digest(edited)==e['after']
        assert read(d/(key+'.files'))=={**x['files'],op:e['after'],test:digest(client+code.encode())}
        fn=verify_java if l=='java' else check_intervals
        fn(output(l,key),plan,e['marker'])
    check('dispatch',a,original)
    if l=='java':
        alt=read(d/'reverse.out')
        assert [row['receiver'] for row in b['uses']]==['list']*3+['queue']
        assert [row['receiver'] for row in alt['binding']['uses']]==['queue']+['list']*3
        assert alt['receiver']==r['receiver'] and alt['read']==a['read']
        assert rc['reversed']==0 and value(l,'reversed')==state
        other=(d/'reverse.test').read_bytes()
        check('reverse-trace',alt,other)
        assert rc['reverse-fault']==1 and value(l,'reverse-fault')==value(l,'fault')!=state
        manifest2=read(d/'reverse-fault.files')
        assert manifest2[op]==hashlib.sha256(fault).hexdigest()
        assert manifest2[test]==hashlib.sha256(other+checked(alt,state).encode()).hexdigest()
        assert b'AssertionError' in (root/'freeze.log').read_bytes()
    print(' receiver',b['owner']['name'],r['receiver'],len(b['uses']),'uses',
          sum(n for _,_,n in a['cases']),'delimited calls')
    if l=='java':
        report=read(d/'goodcheck.step-run.json')
        timed={m['number']:m['sha256'] for m in report['mutants'] if m['class']=='timeout'}
        assert set(timed)=={10,11}
        for number in [0,10,11]:
            k='window'+str(number)
            files=read(d/(k+'.files'))
            assert rc[k]==0 and files[op]==timed.get(number,x['files'][op])
            assert files[test]==sha(Path('/kit/WindowTest.java'))
            window,=re.findall(rb'^WINDOW (.*)$',output(l,k),re.M)
            print(' diagnostic',number,window.decode())
