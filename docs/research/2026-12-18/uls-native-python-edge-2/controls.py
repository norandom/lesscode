from pathlib import Path
import shutil,subprocess,json,time
base=Path('/home/mc/.cache/lesscode/uls-native-python-edge-288')
source=base/'more-itertools-10.5.0'
tool=base/'core'
prior=json.loads((base/'baseline.json').read_text())
variants={
 'other_constructor':('tests/test_more.py','s = mi.seekable(iterable)','s = mi.peekable(iterable)'),
 'receiver_reassigned':('tests/test_more.py','s.relative_seek(2)','s = object()\n        s.relative_seek(2)'),
 'import_shadowed':('tests/test_more.py','s = mi.seekable(iterable)','mi = object()\n        s = mi.seekable(iterable)'),
 'export_removed':('more_itertools/__init__.py','from .more import *  # noqa',''),
 'source_stale':('more_itertools/more.py',None,None),
 'manifest_stale':('pyproject.toml',None,None),
}
rows={}
for name,(relative,old,new) in variants.items():
    p=base/name
    shutil.copytree(source,p)
    target=p/relative
    data=target.read_text()
    if old is None:data+='\n'
    elif name in ('other_constructor','import_shadowed'):
        at=data.index('    def test_relative_seek(self):')
        front,back=data[:at],data[at:]
        assert old in back
        data=front+back.replace(old,new,1)
    else:
        assert old in data
        data=data.replace(old,new,1)
    target.write_text(data)
    cmd=[str(tool),'deconvolute','discover','--lang','python','--root',str(p),'--source-root','more_itertools','--test-root','tests','--reference','pyproject.toml','--file','more_itertools/more.py','--function','relative_seek']
    if name.endswith('_stale'):cmd+=['--expect-snapshot',prior['snapshot']]
    t=time.monotonic()
    proc=subprocess.run(cmd,capture_output=True,timeout=30)
    (base/(name+'.json')).write_bytes(proc.stdout)
    (base/(name+'.stderr')).write_bytes(proc.stderr)
    data=json.loads(proc.stdout) if proc.returncode==0 else {}
    rows[name]={'exit':proc.returncode,'seconds':round(time.monotonic()-t,3),'stderr':proc.stderr.decode(),
                'proposals':len(data.get('leads',{}).get('receiver_tests',[])),
                'complete':data.get('complete'),'review_required':data.get('review_required')}
    if name.endswith('_stale'):assert proc.returncode==3 and 'stale discovery snapshot' in rows[name]['stderr']
    else:assert proc.returncode==0 and rows[name]['proposals']==0 and data['complete'] is False and data['review_required'] is True
old=json.loads(Path('/home/mc/Source/lesscode/docs/research/2026-12-18/uls-native-discovery/baseline.json').read_text())
new=prior
rows['legacy']={'snapshot_equal':old['snapshot']==new['snapshot'],
                'old_fields_equal':all(old[k]==new[k] for k in old if k!='leads'),
                'old_leads_equal':all(old['leads'][k]==new['leads'][k] for k in old['leads'])}
assert all(rows['legacy'].values())
(base/'controls.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps(rows,indent=2))
