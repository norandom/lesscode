"""Compare a fresh run against the original archive, excluding elapsed timings."""
import hashlib
import json
from pathlib import Path
import sys
import tarfile

archive_path, run = map(Path, sys.argv[1:])
def without_times(stream):
    digest=hashlib.sha256()
    count=0
    for line in stream:
        r=json.loads(line)
        del r['micros']
        digest.update(json.dumps(r,sort_keys=True,separators=(',',':')).encode()+b'\n')
        count+=1
    return {'rows':count,'sha256':digest.hexdigest()}

result={}
streams={'streams.jsonl','plain/streams.jsonl'}
names={'offline.json','examples.json','guard/records.json','guard/summary.json',
       'guard/route-audit.json','certificates/checks.json'}
folders={'queries','certificates','guard','plain/queries'}
def selected(name):
    p=Path(name)
    return name in names or (str(p.parent) in folders and p.suffix in ('.smt2','.out'))
observed=set()
with tarfile.open(archive_path,mode='r|xz') as archive:
    for member in archive:
        if not member.isfile():
            continue
        name=member.name.removeprefix('results/')
        if name in streams:
            with (run/name).open('rb') as fresh:
                result[name]=without_times(fresh)
            assert result[name]==without_times(archive.extractfile(member)),name
        elif selected(name):
            assert (run/name).read_bytes()==archive.extractfile(member).read(),name
            observed.add(name)
expected={str(p.relative_to(run)) for p in run.rglob('*') if selected(str(p.relative_to(run)))}
assert observed==expected and streams<=result.keys() and names<=observed
result['additional_files_matched']=len(observed)
result['archive_sha256']=hashlib.sha256(archive_path.read_bytes()).hexdigest()
result['same_machine']=True
print(json.dumps(result,indent=2))
