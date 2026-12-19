"""Independent runner used unchanged by ordinary and observed checks."""
import hashlib, json, os, subprocess, sys, tempfile, uuid
from pathlib import Path

lang, src, test = sys.argv[1:]
def sha(name):
    return hashlib.sha256(Path(name).read_bytes()).hexdigest()

with tempfile.TemporaryDirectory() as work:
    initial = (sha(src), sha(test))
    out = Path(work)/'actual'
    env = dict(os.environ, RESULT=str(out), PYTHONPATH='/trial/rt/pip:.', CARGO_TARGET_DIR=work, PYTHONDONTWRITEBYTECODE='1')
    def execute(*args):
        subprocess.run(args,check=True,env=env)
    node = '/trial/rt/node'
    jdk = '/trial/rt/jdk/bin/'
    if lang == 'python':
        execute('/usr/bin/python3','-m','pytest','-n','1','-q',test)
    if lang == 'javascript':
        execute(node,test)
    if lang == 'typescript':
        execute(node,'/trial/rt/ts/lib/tsc.js','--target','ES2020','--module','commonjs','--skipLibCheck','--outDir',work,src,test)
        execute(node,str(Path(work)/'check.js'))
    if lang == 'java':
        execute(jdk+'javac','-d',work,src,test)
        execute(jdk+'java','-cp',work,'Check')
    if lang == 'rust':
        execute('/usr/local/cargo/bin/cargo','nextest','run','--offline','--test','check')
    n, control = json.loads(out.read_text())
    assert initial == (sha(src),sha(test))
    assert json.loads(os.getenv('LESSCODE_INPUT','2')) == 2
    exit_code = int(control != 5 or ('protected-input' in Path(test).read_text() and n!=2))
    if 'LESSCODE_EVENTS' in os.environ:
        with open(os.environ['LESSCODE_EVENTS'],'a') as f:
            print(json.dumps(dict(worker=uuid.uuid4().hex,attempt=os.environ['LESSCODE_ATTEMPT'],
                entry='verify',test=[test,sha(test)],loaded=[src,sha(src)],provider='meter',
                input=2,initial=0,states=[n],exit=exit_code)),file=f)
    sys.exit(exit_code)
