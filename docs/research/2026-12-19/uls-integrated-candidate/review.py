"""An external operator freezes historical manifests before any new build."""
from pathlib import Path
import subprocess,hashlib,json,os
root=Path('/trial')
repo=root/'authority'
records=root/'records'
kit=Path('/kit')
def git(*args):
    return subprocess.check_output(['git','-c','user.name=operator','-c','user.email=operator@example.invalid',*args],cwd=repo)
def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()
def identities():
    return {str(p):sha(p) for p in [kit/'probe.mjs',kit/'cross.py',kit/'join.py',kit/'review.py',kit/'audit.py',
        root/'tools/node',root/'tools/core',*sorted(p for p in (root/'tools/node_modules').rglob('*') if p.is_file())]}
def policy():
    ref=os.environ.get('LESSCODE_REVIEW_REVISION')
    if not ref or ref!=git('rev-parse','HEAD').decode().strip():
        raise ValueError('review revision')
    return json.loads(git('show',ref+':policy'))
def seal(arms):
    p=policy()
    assert p['tools']==identities() and sorted(arms)==sorted(p['arms'])
    for key in arms:
        assert json.loads((records/key/'manifest').read_bytes())==p['arms'][key]
def verify(key,path):
    expected=policy()['arms'][key]
    actual={str(f.relative_to(path)):sha(f) for f in path.rglob('*') if f.is_file()}
    if expected!=actual:
        raise ValueError('stale endpoint')
if __name__=='__main__':
    git('init','-qb','main')
    arms={f.parent.name:json.loads(f.read_bytes()) for f in (repo/'records').glob('*/manifest')}
    assert len(arms)==6
    (repo/'policy').write_text(json.dumps(dict(arms=arms,tools=identities()),sort_keys=True))
    git('add','policy')
    git('commit','-qm','Reviewed uuid ESM transformations and evidence tools')
    print(git('rev-parse','HEAD').decode().strip())
