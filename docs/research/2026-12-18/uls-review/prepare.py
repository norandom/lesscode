from pathlib import Path
import os,json,hashlib,shutil
w,k,i,v=[Path(os.environ[s]) for s in ('W','K','I','V')]
kit=w/'kit'
# Recreate just the live adapters, never the R337 review file.
env=dict(os.environ,K=str(i))
import subprocess
subprocess.run(['python3','-c',(i/'prepare.py').read_text().split('pins={}')[0]],env=env,check=True)
corrected=kit/'observe.py'
source=(i/'python_fix.py').read_text()
body=source[source.index('    s=path.read_text()'):source.index('    review=get')]
exec('if True:\n'+body,{'path':corrected})
assert hashlib.sha256(corrected.read_bytes()).hexdigest()==(i/'correction.sha256').read_text().splitlines()[1].split()[0]
for p in ['roots.json','review.py','variants.py']:shutil.copyfile(k/p,kit/p)
s=(v/'live.py').read_text().split('def setup():')[0]
s=s.replace('limit=240','limit=300')
(kit/'actions.py').write_text(s)
shutil.copyfile(Path.home()/'.cache/lesscode/uls-invocation-255-evidence/core',w/'tools/old')
assert hashlib.sha256((w/'tools/old').read_bytes()).hexdigest()==(i/'live.sha256').read_text().splitlines()[-1].split()[0]
