from common import *
import sys,re
lang=sys.argv[1]
if lang=='rs':
    s=Path('/kit/names.py').read_text().replace("'names'","'capture'").replace("'payload'","'witness'")
    exec(compile(s,'capture-rust','exec'))
    sys.exit(0)
dst,w,spec=copy(lang,'capture')
path=w/spec['site']
s=path.read_text()
if lang=='py':
    i=s.index('    def load(')
    j=s.index('    def loads_unsafe',i)
    s=s[:i]+re.sub(r'\bf\b','_uls',s[i:j])+s[j:]
elif lang=='java':
    s=re.sub(r'\bcurrent\b','Witness',s)
else:
    s=s.replace('rnds','__uls')
assert s!=path.read_text()
path.write_text(s)
save(dst/'inputs',manifest(w))
if lang in ['java','ts']:
    run(lang,dst,'build-plain',w,['sh','-c',script(lang,'build'),'run',lang,'build'])
cmd=script(lang,'regression').replace('pytest -n','pytest --assert=plain -n')
out=run(lang,dst,'plain',w,['sh','-c',cmd,'run',lang,'regression'])
assert {'java':b'1 tests successful','py':b'1 passed'}.get(lang,b'pass 1') in out
base=read(logs/lang/'base/request')
req={p:[g,role,sha(w/p)] for p,(g,role,_) in base.items()}
for p in req:
    f=dst/'original'/p
    f.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(w/p,f)
save(dst/'request',req)
run(lang,dst,'plan',w,[core,'deconvolute','probe',str(w),str(dst/'request')],3,PATH='/missing')
assert 'binding gap' in (dst/'plan.err').read_text()
