"""Prepare on intact tools, check in a second offline image with a tool masked."""
from pathlib import Path
import sys, subprocess, os, json
root = Path('/trial/final/isolation')
core = '/trial/final/bin/lesscode-core'
langs = ['python','typescript','javascript','java','rust']
decl = '.kiro/specs/meter/step.json'
mode = sys.argv[1]
if mode=='prepare':
    root.mkdir()
    kit=Path('/repo/.kiro/specs/unified-language-support/verification/observed')
    src=(kit/'five.py').read_text()
    (root/'prepare.py').write_text(src[:src.index("Path(source).write_text(body.replace")]+"run('baseline','plan',0)\n")
    (root/'worker.py').write_bytes((kit/'worker.py').read_bytes())
    for lang in langs:
        subprocess.run(['python3','prepare.py',core,lang],cwd=root,check=True)
    sys.exit(0)
rows={}
for lang in langs:
    repo = root/lang/'repo'
    work = root/lang/'baseline'
    pin = json.loads((repo/decl).read_bytes())['base']
    env = dict(os.environ, LESSCODE_REVIEW_REVISION=pin)
    args = [core,'step','check','--declaration',decl,'--work',str(work)]
    proc = subprocess.run(args,cwd=repo,env=env,capture_output=True,timeout=150)
    text = (proc.stdout+proc.stderr).decode()
    (root/f'{mode}-{lang}.log').write_text(text)
    expected = mode==lang or (mode=='javascript' and lang=='typescript')
    rows[lang]=proc.returncode
    print(mode,lang,proc.returncode,flush=True)
    assert proc.returncode==(2 if expected else 0),text[-500:]
    if expected:assert 'changed observation tool' in text,text
(root/f'{mode}.json').write_text(json.dumps(rows,sort_keys=True)+'\n')
