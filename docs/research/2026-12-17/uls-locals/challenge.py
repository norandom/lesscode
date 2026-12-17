from common import *
import re,sys
lang=sys.argv[1]
nodecase=lang in ('js','ts')
base=logs/lang/'base'
request=read(base/'request')
primary,=[p for p,v in request.items() if v[1] in ('bytes','stream','reader','bits')]
test,=[p for p,v in request.items() if v[1].endswith('-test')]

def edit(s,key):
    if nodecase:
        a='rnds[6] ='
        changes={'shadow':(a,'{ const rnds = new Uint8Array(16); void rnds; }\n  '+a),
                 'decoy':(a,'const rnds = new Uint8Array(16);\n  poolBytes[6] ='),
                 'missing':('const rnds =','const detached ='),'wrong':(a,'buf[6] =')}
    if lang=='py':
        a='return self.loads(f.read(), salt)'
        changes={'shadow':(a,'f = f\n        '+a),
                 'decoy':(a,'f = None\n        return self.loads(input_stream.read(), salt)'),
                 'missing':('def load(self, f:', 'def load(self, detached:'),
                 'wrong':(a,'return self.loads(salt.read(), salt)')}
    if lang=='java':
        a='final int current = super.read();'
        changes={'shadow':(a,a+'\n        class Shadow { int current; }'),
                 'decoy':(a,'final int unit = super.read();\n        final int current = 0;'),
                 'missing':(a,'final int detached = super.read();'),
                 'wrong':('lastChar = current;', 'lastChar = EOF;')}
    if lang=='rs':
        a='self.push_header(Mode::Alphanumeric, data.len())?;'
        changes={'shadow':(a,'let data = data;\n        '+a),
                 'decoy':(a,'let data: &[u8] = &[];\n        self.push_header(Mode::Alphanumeric, payload.len())?;'),
                 'missing':('push_alphanumeric_data(&mut self, data:', 'push_alphanumeric_data(&mut self, detached:'),
                 'wrong':('for chunk in data.chunks(2)', 'for chunk in other.chunks(2)')}
    a,b=changes[key]
    if lang=='rs':
        start=s.index('pub fn push_alphanumeric_data')
        end=s.index('\n    }',start)
    elif lang=='py':
        start=s.index('    def load(')
        end=s.index('    def loads_unsafe',start)
    else: start,end=0,len(s)
    part=s[start:end]
    assert part.count(a)==1,(a,part.count(a))
    if key=='decoy':
        old,new={'py':('f','input_stream'),'java':('current','unit'),'rs':('data','payload')}.get(lang,('rnds','poolBytes'))
        part=re.sub(r'\b'+old+r'\b',new,part)
        a=re.sub(r'\b'+old+r'\b',new,a)
    return s[:start]+part.replace(a,b)+s[end:]

for key in ['shadow','decoy','missing','wrong','aux','stale']:
    dst,w,spec=copy(lang,key)
    src=w/spec['site']
    if key in ['shadow','decoy']:
        src.write_text(edit(src.read_text(),key))
        save(dst/'inputs',manifest(w))
        if lang in ['java','ts']:
            run(lang,dst,'build-plain',w,['sh','-c',script(lang,'build'),'run',lang,'build'])
        cmd=script(lang,'regression').replace('pytest -n','pytest --assert=plain -n')
        out=run(lang,dst,'plain',w,['sh','-c',cmd,'run',lang,'regression'])
        assert {'java':b'1 tests successful','py':b'1 passed','rs':b'1 test run: 1 passed'}.get(lang,b'pass 1') in out+(dst/'plain.err').read_bytes()
    else:
        for p in request:
            path=w/p
            path.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(base/'original'/p,path)
        path=w/(test if key=='aux' else primary)
        if key=='aux':
            old={'java':'lexer','py':'stream','rs':'bits'}.get(lang,'random')
            s=path.read_text()
            path.write_text(re.sub(r'\b'+old+r'\b','otherLocal',s))
            assert s!=path.read_text()
        elif key=='stale': path.write_text(path.read_text()+'\n')
        else: path.write_text(edit(path.read_text(),key))
    req={p:[g,role,sha(w/p)] for p,(g,role,_) in request.items()}
    for p in req:
        path=dst/'original'/p
        path.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(w/p,path)
    save(dst/'request',request if key=='stale' else req)
    out=run(lang,dst,'refuse',w,[core,'deconvolute','probe',str(w),str(dst/'request')],3,PATH='/missing')
    assert not out and all(sha(w/p)==v[2] for p,v in req.items())
    err=(dst/'refuse.err').read_text()
    assert (test if key=='aux' else primary) in err and ('stale' if key=='stale' else 'binding gap') in err,err
    print(key,err.strip())
