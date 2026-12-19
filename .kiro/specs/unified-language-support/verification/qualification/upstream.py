"""Run unmodified upstream suites independently of the observer and regression."""
from pathlib import Path
import hashlib, json, os, shutil, subprocess
assert __debug__
home=Path('/trial')
report={}
for language,source,suite in [('py','more_itertools/more.py','tests/test_more.py'),('js','index.js','test.js')]:
    py=language=='py'
    root=home/'projects/sources'/language
    def git(*args):
        return subprocess.check_output(['git',*args],cwd=home/(language+'-case'))
    revisions=git('rev-list','--reverse','HEAD').decode().splitlines()
    def read(rev,name):
        return git('show',revisions[rev]+':'+name)
    assert (root/source).read_bytes()==read(0,source)
    assert (root/suite).read_bytes()==read(0,suite)
    rows={}
    for name,i in [('unchanged',0),('fault',2),('equivalent',4)]:
        path=home/'upstream'/language/name
        shutil.copytree(root,path)
        (path/source).write_bytes(read(i,source))
        args=['/usr/bin/python3','-m','pytest','-n','2','-q','tests'] if py else ['/trial/rt/node','/trial/node_modules/ava/cli.js','test.js']
        p=subprocess.run(args,cwd=path,capture_output=True,timeout=180,
            env=dict(os.environ,PYTHONPATH='/trial/rt/pip:.',PYTHONDONTWRITEBYTECODE='1'))
        print(language,name,p.returncode,flush=True)
        for field in ('stdout','stderr'):
            path.with_suffix('.'+field).write_bytes(getattr(p,field))
        assert (path/source).read_bytes()==read(i,source)
        assert (path/suite).read_bytes()==read(0,suite)
        rows[name]=dict(exit=p.returncode,source=hashlib.sha256(read(i,source)).hexdigest(),
            test=hashlib.sha256(read(0,suite)).hexdigest(),command=args)
    report[language]=rows
(home/'upstream/results.json').write_text(json.dumps(report,indent=2)+'\n')
