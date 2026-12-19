"""Static scope is the reviewed fixture, Rust makes the worker decision."""
import hashlib
import json
from pathlib import Path
import secrets
import subprocess
import sys
import time
import inputs as f

lang = sys.argv[1]
py = lang=='py'
method = 'relative_seek' if py else 'enqueue'
actual = 'python' if py else 'javascript'
root=Path('/trial')/lang
core=['/trial/core','deconvolute']
equiv=f.original.replace(f.old,'max(0, self._index + count)' if py else 'this.#head = (node);')
assert f.original!=equiv
(root/f.alternate).write_text(f.fault)
labels=['original','reference','equal','unknown','missing','alternative','fault','retry','repair']


def run(label):
    protected=label!='original'
    source={'equal':equiv,'fault':f.fault,'retry':f.intervening}.get(label,f.original)
    (root/f.source).write_text(source)
    (root/f.test).write_text(f.protected if protected else f.upstream)
    alt=label=='alternative'
    chosen=f.alternate if alt else f.source
    ticket=lang+'-'+label+'-'+secrets.token_hex(8)
    d=Path('/trial/raw')/ticket
    d.mkdir()
    raw=subprocess.check_output(core+['inventory','--root',str(root),'--lang',actual,'--file',chosen],timeout=30)
    (d/'inventory.json').write_bytes(raw)
    inv=json.loads(raw)
    env={'PROTECTED':str(int(protected)), 'DROP':str(int(label=='missing'))}
    if label!='unknown':
        env['ALTERNATE']=str(int(alt))
    config=dict(language=actual,source_root=str(root),files=[chosen],functions={chosen:[method]},
                expect_snapshot=inv['snapshot'],test_paths=[f.test],timeout_ceiling_s=90,timeout_floor_s=90,
                test=['python','/trial/probe.py',lang,ticket],env=env)
    (d/'config.json').write_text(json.dumps(config,indent=2))
    cmd=core+['run','--config',str(d/'config.json'),'--workers','1','--only','1','--work',
              '/trial/work-'+ticket,'--out',str(d/'receipt.json'),'--no-reuse']
    start=time.time()
    p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=180)
    (d/'run.log').write_bytes(p.stdout)
    (d/'run.json').write_text(json.dumps(dict(command=cmd,start=start,end=time.time(),status=p.returncode)))
    expected=3 if label in ['alternative','fault','retry'] else 2 if label in ['missing','unknown'] else 0
    print(ticket, p.returncode, p.stdout.decode()[-210:],flush=True)
    assert (d/'receipt.json').exists()
    r=json.loads((d/'receipt.json').read_text())
    w=r['review']['worker']
    print(w['gap'],len(w['invocations']),flush=True)
    assert p.returncode==expected
    if expected==3:
        assert r['void'] and r['review']['unexecuted']==[1] and w['gap']=='observed difference'
    else:
        assert r['counts_by_class']=={'killed':1} and not r['void']
        assert r['incomplete']==(expected==2)
    if label=='missing':
        assert 'state' in w['gap']
    else:
        assert len(w['invocations'])==(2 if expected==3 else 3)
        assert len(w['invocations'][0]['controls'])==4
        if label=='unknown':
            assert w['selection']['choice'] is None and 'unknown dispatch' in w['gap']
        else:
            assert w['selection']['choice']==int(alt)
        if expected==0:
            assert w['gap'] is None


for stage in labels:
    run(stage)
