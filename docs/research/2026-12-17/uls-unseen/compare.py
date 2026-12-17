from common import *
truth={'py':('10,20','10,30'),'js':('2,7','1,7'),'ts':('0,1,7','0,2,0'),
       'java':('null,2,A','null,1,B'),'rs':('bc,1','bc,0')}
def commands(l,test):
    cmd=lambda action:['/bin/sh','/kit/runner.sh',l,action,test]
    return (cmd('build') if l in ('ts','java') else None),cmd('tests')
def change(l,src):
    a,b=read(oracle(l)/'change')
    data=src.read_bytes()
    assert data.count(a.encode())==1
    src.write_bytes(data.replace(a.encode(),b.encode()))
def result(l,key,w,test,expect=0,marker=None,edge=False):
    build,cmd=commands(l,test)
    if build:
        p=run(l,key+'-build',w,build)
        assert not p.returncode,(p.stdout[:350],p.stderr[:350])
    p=run(l,key,w,cmd)
    s=p.stdout+p.stderr
    assert p.returncode==expect,(s[:450],s[-280:])
    if marker:assert marker.encode() in s,(key,marker,s[-250:])
    if edge:assert ('STATE='+truth[l][int(expect!=0)]).encode() in s,(key,s[-230:])
def exercise(l,keys):
    d=logs/l
    assert (d/'eligible').exists()
    op,test=choose(l,read(d/'start.out'))
    for key in keys:
        w=arm(l,key)
        fault=key=='fault'
        if fault:change(l,w/op)
        if key=='equal':(w/op).write_bytes((w/op).read_bytes()+b'\n')
        before=scan(l,key+'-selection',w)
        assert choose(l,before)==(op,test)
        result(l,key+'-suite',w,test)
        traced=arm(l,key+'-trace')
        if fault:change(l,traced/op)
        if key=='equal':(traced/op).write_bytes((traced/op).read_bytes()+b'\n')
        assert manifest(traced)==before['files']
        item=before['entry']
        data=(traced/op).read_bytes()
        i=item['offset']
        (traced/op).write_bytes(data[:i]+item['insert'].encode()+data[i:])
        assert sha(traced/op)==item['after']
        result(l,key+'-reached',traced,test,marker=item['marker'])
        for directory in [w,traced]:
            p=directory/test
            p.write_bytes(p.read_bytes()+(oracle(l)/'extra').read_bytes())
        rc=(100 if l=='rs' else 1) if fault else 0
        result(l,key+'-client',w,test,rc,edge=True)
        result(l,key+'-observed',traced,test,rc,item['marker'],True)
        save(d/(key+'.pair'),[sha(w/op),sha(w/test),sha(traced/op),sha(traced/test),item['marker']])
if __name__=='__main__':exercise(sys.argv[1],sys.argv[2:])
