"""Recheck a clean history after each deliberate working-tree substitution."""
from pathlib import Path
import json, os, subprocess, sys
core=sys.argv[1]
decl='.kiro/specs/import/step.json'
doc=json.loads(Path(decl).read_bytes())
os.environ['LESSCODE_REVIEW_REVISION']=doc['base']
review,=json.loads(Path('.kiro/observers.json').read_bytes())
for endpoint in review['pairs'][1:]:
    path=Path(endpoint['location'])
    data=path.read_bytes()
    try:
        path.write_bytes(data+b'\n')
        p=subprocess.run([core,'step','plan','--declaration',decl,'--out','../dirty.json','--work','../dirty'],capture_output=True)
        assert p.returncode!=0 and b'uncommitted endpoint' in p.stdout+p.stderr,p
        print('refused',path)
    finally:
        path.write_bytes(data)
