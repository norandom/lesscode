from measure import *
def controls(l,d,w,t,plan,a):
    original=t.read_text()
    lines=original.splitlines(True)
    pos=a['site'][1]-1
    receiver=a['receiver']
    indent=re.match(r'\s*',lines[pos])[0]
    for key,idx,expected in [('before',pos,'receiver reassigned'),('after',pos+1,'receiver changed before read')]:
        # A second assignment need not change identity. Do not silently drop it.
        stmt=indent+receiver+'='+receiver+('' if l=='py' else ';')+'\n'
        src=''.join(lines[:idx]+[stmt]+lines[idx:])
        if l=='java':src=src.replace('final Queue<E>','Queue<E>')
        if l=='js':src=src.replace('const '+receiver+' =','let '+receiver+' =')
        t.write_text(src)
        (d/(key+'.test')).write_text(src)
        assert plan(key,w)['gap']==expected
    if l=='java':
        adds=[s for s in lines if 'list.add(' in s]
        assert len(adds)==3
        revised=''.join(s for s in lines if s not in adds)
        revised=revised.replace('<>(list);','<>(Arrays.asList((E) "A", (E) "B", (E) "C"));')
        j=revised.rindex('    }')
        revised=revised[:j]+''.join(adds)+revised[j:]
        t.write_text(revised)
        (d/'reverse.test').write_text(revised)
        alt=plan('reverse',w)
        assert alt['receiver']==receiver and alt['read']==a['read']
        assert alt['binding']['uses'][0]['basis']=='constructor name'
    t.write_text(original)
def delimit(l,plan,code):
    def write(msg):
        if l=='py':return "    __import__('sys').stderr.write('"+msg+"\\n')\n"
        if l=='java':return 'java.lang.System.err.println("'+msg+'");\n'
        if l=='rs':return '::std::eprintln!("'+msg+'");\n'
        return 'globalThis.console.error("'+msg+'");\n'
    cursor=0
    pieces=[]
    for i,(_,call,n) in enumerate(plan['cases']):
        if l=='java':
            start=code.index('try {',cursor)
            end=code.index('__uls+=java.lang.String.valueOf',start)
        else:
            stmt=('    ' if l=='py' else 'let __out = ' if l=='rs' else '')+call+('' if l=='py' else ';')+'\n'
            block=stmt*n
            start=code.index(block,cursor)
            end=start+len(block)
        pieces.extend([code[cursor:start],write('SITE_IN_'+str(i)),code[start:end],write('SITE_OUT_'+str(i))])
        cursor=end
    return ''.join(pieces)+code[cursor:]
def dispatch(l,key,x,a,state,original=None):
    op,test=pair(x)
    w=arm(l,key)
    d=logs/l
    if original:shutil.copyfile(original,w/test)
    e=x['entry']
    src=(w/op).read_bytes()
    i=e['offset']
    (w/op).write_bytes(src[:i]+e['insert'].encode()+src[i:])
    assert sha(w/op)==e['after']
    append(w,test,delimit(l,a,checked(a,state)))
    save(d/(key+'.files'),manifest(w))
    data=suite(l,key,w,test)
    assert terminal(data)==state
    check_intervals(data,a,e['marker'])
def check_intervals(data,plan,marker):
    events=re.findall('SITE_(?:IN|OUT)_[0-9]+|'+re.escape(marker),data.decode())
    wanted=[]
    for i,(_,_,n) in enumerate(plan['cases']):
        wanted+=['SITE_IN_'+str(i)]+[marker]*n+['SITE_OUT_'+str(i)]
    assert events[events.index('SITE_IN_0'):]==wanted or (
        [e for e in events if e!=marker]==[e for e in wanted if e!=marker] and
        events[events.index('SITE_IN_0'):events.index(wanted[-1])+1]==wanted),events
def observe(l,x,a,state):
    dispatch(l,'dispatch',x,a,state)
    if l=='java':
        d=logs/l
        b=read(d/'reverse.out')
        w=arm(l,'reversed')
        op,test=pair(x)
        shutil.copyfile(d/'reverse.test',w/test)
        append(w,test,checked(b,state))
        assert terminal(suite(l,'reversed',w,test))==state
        dispatch(l,'reverse-trace',x,b,state,d/'reverse.test')
