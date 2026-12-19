"""Reconstruct the R418 and R419 inputs and recheck all 40 bindings on the installed CLI."""
from pathlib import Path
import hashlib, json, os, subprocess, sys, tarfile
assert __debug__
root=Path('/repo/docs/research/2026-12-19')
prior=root/'uls-direct-effects'
os.environ['T']=str(prior)
sys.path.insert(0,str(prior))
from fixtures import project
source=(root/'uls-dispatch/dispatch.py').read_text()
scope={}
exec(compile(source[:source.index('def execute():')], 'dispatch.py','exec'),scope)
out=Path(sys.argv[1]).absolute()
out.mkdir()
results={}
for group,make,arms in [('direct-effects',project,['base','repeat','equal','omit','alternate']),
                         ('dispatch',scope['project'],['sample','again','other'])]:
    with tarfile.open(root/('uls-'+group)/'results.tar.xz') as tar:
        for lang in ['rust','java','typescript','javascript','python']:
            for arm in arms:
                key=lang+'-'+arm
                files,test,paths,index=make(lang,arm)
                dest=out/key
                dest.mkdir()
                for name,body in files.items():
                    file=dest/name
                    file.parent.mkdir(parents=True,exist_ok=True)
                    file.write_text(body)
                original=json.load(tar.extractfile('evidence/'+key+'/artifacts.json'))
                assert {k[4:]:v for k,v in original.items() if k.startswith('src/')}=={
                    name:hashlib.sha256((dest/name).read_bytes()).hexdigest() for name in files}
                direct=group=='direct-effects'
                target=paths[index if direct else 1]
                data=subprocess.check_output(['/trial/final/bin/lesscode-core','deconvolute','discover','--reviewed',
                    '--root','.', '--lang',lang,'--file',target,'--function','ping'],cwd=dest,timeout=60)
                (out/(key+'.json')).write_bytes(data)
                d=json.loads(data)
                b,=[b for b in d['bindings'] if b['use'][0]==test and d['leads'][test]['calls'][b['use'][1]]['name']=='ping']
                assert b['test'] and b['caller'] and not b['observer']['gap']
                assert {a['definition'][0] for a in b['alternatives']}>=set(paths)
                if direct:assert b['static_target'][0]==target
                else:assert b['static_target'] is None and b['gap']
                results[key]=dict(test=test,selected=b['static_target'],gap=b['gap'])
print(json.dumps(results,indent=2,sort_keys=True))
