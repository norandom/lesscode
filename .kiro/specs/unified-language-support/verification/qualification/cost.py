"""Count tracked file sizes once per path, including tests inside production modules."""
from collections import Counter, defaultdict
from pathlib import PurePosixPath
import json, subprocess, sys
assert __debug__
def git(*args):
    return subprocess.check_output(['git',*args])
def category(f):
    path=PurePosixPath(f)
    if f.startswith('native/src/'):
        if f.startswith('native/src/adapters/'):
            return 'language adapters' if path.parts[3] in ('python','java','rust','javascript','typescript') else 'common adapters'
        if f.startswith('native/src/step/'):return 'step'
        if f.startswith('native/src/scope/'):return 'scope'
        return 'other engine'
    if f.startswith(('native/tests/','native/adapters/fixtures/','tests/')):return 'tests and fixtures'
    if path.name in ('Cargo.toml','Cargo.lock'):return 'cargo manifests and locks'
    if f.startswith('native/'):return 'other native files and configuration'
    if f.startswith(('.dagger/','.github/','scripts/','tools/','verification/','dagger.json')):return 'tooling and CI'
    if f.startswith('.agents/skills/'):return 'distributed skills'
    if f.startswith('docs/research/'):return 'research and archives'
    if f.startswith('.kiro/specs/unified-language-support/verification/'):return 'published qualification'
    if f.startswith('.kiro/'):return 'other Kiro'
    if f.startswith(('docs/','README.md')):return 'other documentation'
    return 'other tracked files'
def inventory(rev):
    totals=defaultdict(Counter)
    files={}
    for entry in git('ls-tree','-rlz',rev).split(b'\0'):
        if not entry:continue
        row,name=entry.split(b'\t',1)
        mode,kind,oid,size=row.split()
        if kind!=b'blob':continue
        f=name.decode()
        c=totals[category(f)]
        c.update(files=1,bytes=int(size))
        files[f]=(oid.decode(),int(size))
    return totals,files
def lines(data):
    return data.count(b'\n')+int(bool(data) and not data.endswith(b'\n'))
refs=[git('rev-parse',r+'^{commit}').decode().strip() for r in ['v2.5.1','85261a25',sys.argv[1]]]
snapshots={}
trees={}
for rev in refs:
    totals,files=inventory(rev)
    trees[rev]=files
    paths=[k for k in files if k.startswith('native/src/') and k.endswith('.rs')]
    stream=subprocess.run(['git','cat-file','--batch'],input=''.join(files[k][0]+'\n' for k in paths).encode(),
        stdout=subprocess.PIPE,check=True).stdout
    for f in paths:
        line,stream=stream.split(b'\n',1)
        oid,kind,size=line.split()
        assert oid.decode()==files[f][0] and int(size)==files[f][1]
        totals[category(f)]['rs_lines']+=lines(stream[:int(size)])
        stream=stream[int(size)+1:]
    assert not stream
    snapshots[rev]=totals
comparisons={}
for old in refs[:-1]:
    new=refs[-1]
    delta=defaultdict(Counter)
    changes={}
    for f in sorted(set(trees[old])|set(trees[new])):
        before=trees[old].get(f,(None,0))
        after=trees[new].get(f,(None,0))
        if before==after:continue
        kind='added' if not before[0] else 'deleted' if not after[0] else 'modified'
        row=delta[category(f)]
        row[kind]+=1
        row['bytes']+=after[1]-before[1]
        if f.startswith('native/src/'):changes[f]=kind
    for entry in git('diff','--no-renames','--numstat','-z',old,new,'--','native','tests','tools','scripts','.agents','model').split(b'\0'):
        if not entry:continue
        add,remove,name=entry.split(b'\t',2)
        if add!=b'-':
            delta[category(name.decode())].update(insertions=int(add),deletions=int(remove))
    assert sum(c['bytes'] for c in delta.values())==sum(s*sum(c['bytes'] for c in snapshots[r].values()) for s,r in [(1,new),(-1,old)])
    comparisons[old]=dict(delta=delta,engine_paths=changes)
print(json.dumps(dict(revisions=refs,totals=snapshots,comparisons=comparisons),indent=2,sort_keys=True))
