from measure import *
l='java'
d=logs/l
op,test=pair(read(d/'start.out'))
mutants={m['number']:m for m in read(d/'goodcheck.step-run.json')['mutants'] if m['class']=='timeout'}
assert set(mutants)=={10,11}
for number,old,new in [(0,None,None),(10,b'end >= maxElements',b'end > maxElements'),(11,b'end = 0;',b';')]:
    key='window'+str(number)
    w=arm(l,key)
    if old:
        p=w/op
        lines=p.read_bytes().splitlines(True)
        m=mutants[number]
        i=m['site']['start_line']-1
        assert lines[i].count(old)==1
        lines[i]=lines[i].replace(old,new)
        p.write_bytes(b''.join(lines))
        assert sha(p)==m['sha256']
    shutil.copyfile('/kit/WindowTest.java',w/test)
    save(d/(key+'.files'),manifest(w))
    data=suite(l,key,w,test)
    value,=re.findall(rb'^WINDOW (.*)$',data,re.M)
    print(number,sha(w/op),value.decode())
