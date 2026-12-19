"""Recheck both committed repairs offline and reject a subsequent unreviewed source change."""
import os, json, subprocess
from pathlib import Path
assert __debug__
root=Path('/trial/final')
core=root/'bin/lesscode-core'
for key in [os.environ['CASE']]:
    path=root/('replay-'+key)/'fresh'
    spec=json.loads((path/'.kiro/specs/fixture/step.json').read_bytes())
    args=[core,'step','guard','--branch','main','--revision','HEAD']
    env=dict(os.environ,LESSCODE_REVIEW_REVISION=spec['base'],PATH='/usr/bin:/bin')
    before=(path/'ledger').read_bytes()
    def guard():
        p=subprocess.run(args,cwd=path,capture_output=True,env=env,timeout=90)
        print(key,p.returncode,(p.stdout+p.stderr).decode()[-400:],flush=True)
        assert before==(path/'ledger').read_bytes()
        return p.returncode
    assert guard()==0
    source=path/json.loads((path/'review.json').read_bytes())['source']
    with source.open('ab') as stream:stream.write(b'\n')
    subprocess.run(['git','-c','user.name=case','-c','user.email=case@example.invalid','commit','-qm','stale',source],cwd=path,check=True)
    assert guard()==1
