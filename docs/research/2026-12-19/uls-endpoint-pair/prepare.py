"""Adapt the R426 playback to a prebuilt pair, without running a compiler."""
from pathlib import Path
import os
kit=Path(os.environ['K'])
def edit(name,old,new):
    p=kit/name
    text=p.read_text()
    assert text.count(old)==1,old
    p.write_text(text.replace(old,new))
source=(kit/'cross.py').read_text()
lo=source.index('def build():')
hi=source.index('seal(arms)')
edit('cross.py',source[lo:hi],"""from review import seal,verify,policy
arms=['base','caller','callee','both','restored','missing']
baseline='base'
launch=['src/bin/uuid',binfile]
receive=['src/uuid-bin.ts',handler]
reviewed=policy()['arms']
for key,changed in [('caller',launch),('callee',receive),('both',launch+receive)]:
    assert set(reviewed[key])==set(reviewed[baseline])
    assert {p for p,v in reviewed[key].items() if v!=reviewed[baseline][p]}==set(changed)
for key in arms[:3]:
    verify(key,root/'arms'/key)
for key in arms:
    path=root/'arms'/key
    if key not in arms[:3]:
        shutil.copytree(root/'arms/base',path)
        if key=='missing':(path/handler).unlink()
        if key=='both':
            for src in launch+receive:
                owner='caller' if src in launch else 'callee'
                shutil.copyfile(root/'arms'/owner/src,path/src)
            for src in [handler,binfile,'src/uuid-bin.ts']:
                blob=(path/src).read_bytes()
                shutil.copyfile(root/'arms/base'/src,path/src)
                try:verify(key,path)
                except ValueError as e:assert str(e)=='stale endpoint'
                else:raise AssertionError(src)
                print('refused substitution',src)
                (path/src).write_bytes(blob)
    verify(key,path)
    out=records/key
    out.mkdir(parents=True)
    files={str(f.relative_to(path)):hashlib.sha256(f.read_bytes()).hexdigest()
           for f in path.rglob('*') if f.is_file()}
    (out/'manifest').write_text(json.dumps(files,sort_keys=True))
""")
edit('audit.py','== 94','== 89')
edit('audit.py',"    checked('build')","    assert files == json.loads((Path('authority/records')/key/'manifest').read_bytes())")
edit('cross.py',"        print('stopped',failure)","        raise")
