from measure import *
import traceback
assert not (root/'oracle').exists()
def freeze(l):
    d=logs/l
    lang,query=specs[l]
    def plan(key,w,rev=None,stale=False):
        args=[tool,'deconvolute','amplify',w,lang,query]+([rev] if rev else [])
        p=run(l,key,root,args,PATH='/missing')
        if stale:
            assert p.returncode==3 and b'stale input' in p.stderr and not p.stdout
            return
        assert not p.returncode,p.stderr[:250]
        x=json.loads(p.stdout)
        assert not x['complete']
        print(l,key,x.get('gap',x.get('read')),x['site'],flush=True)
        return x
    raw=plan('raw',root/'fresh'/l)
    w=arm(l,'review')
    x=scan(l,'start',w)
    op,test=pair(x)
    a=plan('derive',w,x['snapshot'])
    t=w/test
    original=t.read_bytes()
    t.write_bytes(original+b'\n')
    plan('stale',w,x['snapshot'],True)
    t.write_bytes(original)
    moved=w/('moved'+t.suffix)
    t.rename(moved)
    m=plan('moved',w)
    moved.unlink()
    assert plan('missing',w)['gap']=='no direct test'
    t.write_bytes(original)
    dup=w/('duplicate'+(w/op).suffix)
    shutil.copyfile(w/op,dup)
    assert plan('duplicate',w)['gap']=='ambiguous'
    dup.unlink()
    if 'gap' in a:return
    assert a['code']==m['code'] and m['site'][0]==moved.name
    shadow={'js':'const globalThis = {};','ts':'const globalThis = {};',
            'java':'class java {}','py':'print = None','rs':'fn amplified() {}'}
    t.write_bytes(original+('\n'+shadow[l]+'\n').encode())
    assert plan('capture',w)['gap']=='observer collision'
    lines=original.decode().splitlines(keepends=True)
    loc=a['site'][1]
    t.write_text(''.join(lines[:loc]+['\n']*5+lines[loc:]))
    assert plan('range',w)['gap']=='no terminal read'
    # Rename only identifiers in the enclosing fixture, leaving Java packages intact.
    start=next((i for i,s in enumerate(lines) if 'class ' in s and 'Test' in s),0) if l=='java' else 0
    if l=='py':start=max(i for i,s in enumerate(lines[:loc]) if s.strip().startswith('def test_'))
    rewritten=re.sub(r'\b'+re.escape(a['receiver'])+r'\b','sampleReceiver',''.join(lines[start:]))
    t.write_text(''.join(lines[:start])+rewritten)
    (d/"renamed-test").write_bytes(t.read_bytes())
    renamed=plan('renamed',w)
    assert renamed['receiver']=='sampleReceiver'
    t.write_bytes(original)
    assert plan('restore',w,x['snapshot'])==a
    values=[]
    for key in ['one','two']:
        w=arm(l,key)
        assert manifest(w)==x['files']
        append(w,test,a['code'])
        values.append(terminal(suite(l,key,w,test)))
    assert values[0]==values[1]
    extra=checked(a,values[0])
    assert len(extra.encode())<=32768 and len(a['cases'])<=8
    (d/'check').write_text(extra)
    save(d/'frozen',dict(value=values[0],source=x['snapshot'],check=sha(d/'check'),plan=sha(d/'derive.out')))
    print(l,'frozen',values[0],flush=True)
for l in sys.argv[1:]:
    try:freeze(l)
    except Exception:traceback.print_exc()
