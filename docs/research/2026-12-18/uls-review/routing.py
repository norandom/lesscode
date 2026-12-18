from pathlib import Path
import os,json,hashlib,shutil,subprocess
w,k,i=[Path(os.environ[s]) for s in ('W','K','I')]
def read(p):return json.loads(p.read_bytes())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True)+'\n')
original=w/'kit'
corrected=w/'routed'
shutil.copytree(original,corrected)
s=(i/'prepare.py').read_text().split('pins={}')[0]
s=s.replace("kit=w/'kit'","kit=w/'routed'").split("put('trace.mjs'")[0]
subprocess.run(['python3','-c',s],env=dict(os.environ,K=str(i)),check=True)
assert hashlib.sha256((corrected/'observe.py').read_bytes()).hexdigest()==(i/'live.sha256').read_text().splitlines()[1].split()[0]
support=['observe.py','runner.sh','trace.mjs','controls.py','measure.py','common.py']
adapter=hashlib.sha256(b''.join((corrected/s).read_bytes() for s in support)).hexdigest()
pins=read(original/'review.json')
for l in ['js','java','ts','rs']:
    d=w/'logs'/l
    pin=read(d/'review.json')
    doc=pin['doc']
    assert doc['language']!='python'
    if l!='rs':
        files=sorted(d.glob('fault.base-run.first-run-*.log'))
        assert len(files)==2 and all("assert l=='py'" in f.read_text() for f in files)
        assert read(d/'fault.expected.json')['status']=='incomplete' and not (d/'fault.step-run.json').exists()
        for parent in ['logs','jobs','sessions','.']:
            (w/parent/l).rename(w/parent/(l+'-initial'))
        subprocess.run(['git','clone','-qb','main',w/'prev/logs'/l/'history.bundle',w/l],check=True)
        old=w/'logs'/(l+'-initial')
        d.mkdir()
        rows=list(map(json.loads,(old/'calls').read_text().splitlines()))
        for r in rows:
            if r[0] in ['start','derive','baseline','baseline-build']:
                for ext in ['out','err']:
                    name=r[0]+'.'+ext
                    shutil.copyfile(old/name,d/name)
            else:r[0]='initial-'+r[0]
        (d/'calls').write_text(''.join(json.dumps(r)+'\n' for r in rows))
        (w/(l+'.log')).rename(w/(l+'-initial.log'))
    else:
        assert len((d/'calls').read_text().splitlines())==3 and not (w/'sessions/rs').exists()
        (w/'rs-held').rename(w/'rs')
        (w/'rs.log').rename(w/'rs-held.log')
    config=doc['observation_v1']
    config['worker']['adapter']=adapter
    del config['reviewed']
    config['reviewed']=hashlib.sha256(json.dumps(pin,sort_keys=True).encode()).hexdigest()
    save(d/'review.json',pin)
    pins[doc['language']]=pin
save(corrected/'review.json',pins)
