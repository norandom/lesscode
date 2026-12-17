from common import *
import sys
lang,challenge=sys.argv[1:]
base=logs/lang/'base'
dst,w,spec=copy(lang,challenge)
req=read(base/'request')
primary,=[p for p,v in req.items() if v[1] in ('bytes','stream','reader','bits')]
for p in req:
    f=w/p
    f.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(base/'original'/p,f)
name={'py':'native_events.py','java':'compiled.py','rs':'compiled.py'}.get(lang,'loader.mjs')
helper=Path('/kit')/name
if helper.exists(): save(dst/'helper',sha(helper))
if challenge=='scope':
    path=w/primary
    if lang=='py': path.write_text(path.read_text()+'\nrepr = str\n')
    elif lang=='java':
        path.write_text(path.read_text()+'\nclass Witness {}\n')
    elif lang=='rs': path.write_text('macro_rules! format { () => {} }\n'+path.read_text())
    else: path.write_text(path.read_text()+'\nconst __uls = () => {};\n')
    req[primary][2]=sha(path)
    shutil.copyfile(path,dst/'changed')
elif challenge=='partial':
    del req[primary]
elif challenge=='absent': assert not helper.exists()
elif challenge=='substitute': assert helper.read_bytes().endswith(b'changed\n')
else: raise ValueError(challenge)
save(dst/'request',req)
out=run(lang,dst,'refuse',w,[core,'deconvolute','probe',str(w),str(dst/'request')],3,PATH='/missing')
assert not out and all(sha(w/p)==v[2] for p,v in req.items())
err=(dst/'refuse.err').read_text()
why={'absent':'missing provider '+name,'substitute':'changed provider '+name,
     'scope':'binding gap','partial':'missing or competing observer role'}[challenge]
assert why in err and (challenge!='scope' or primary in err),err
print(lang,challenge,err.strip())
