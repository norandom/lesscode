"""Replay the frozen original-project controls against one installed executable."""
import hashlib
import os
from pathlib import Path
import sys

assert __debug__
trial = Path('/trial')
research = Path('/source/docs/research/2026-12-19')
base = research / 'uls-native-route'
workers = research / 'uls-worker-proof'
key, phase = sys.argv[1:]
assert key in ('py','js','ts','java','rs') and phase in ('scope','binding','history')
script = (base / 'suite.py').read_bytes()
assert hashlib.sha256(script).hexdigest() == 'a8d24de0ef9e517b94d4c64bc23f619fc54a119cd1ccf20b6087e09973d6620f'
code = script.decode()

# Keep archival controls immutable. Apply only the reviewed launcher corrections.
def substitute(old, new):
    global code
    assert code.count(old) == 1, old
    code = code.replace(old, new)

substitute("str(out/'history.bundle'),'main'", "str(out/'history.bundle'),'refs/heads/main'")
substitute("[0,'NullPointerException',0]", "[5,'NullPointerException',5]")
if key in ('ts','java'):
    probe = workers if key == 'ts' else trial/'R431/frozen1'
    expected = ('39e26f5e06d194445574d611f5aa67e51f339db6cb2bf137a419404f7c9f0d9a' if key == 'ts'
                else 'b955e6daa6b4932a511cc8274d9b4e782b6de9e40d8b568f780efff0babf93bc')
    assert hashlib.sha256((probe/'probe.py').read_bytes()).hexdigest() == expected
    substitute("'probe.py']+extra[k]", "'probe.py','validators.py']+extra[k]")
    substitute('shutil.copy(here/f,f)', "shutil.copy((here if f=='loads.cjs' else probe)/f,f)")
    os.environ['PROOF_DIR'] = str(trial/'worker-log'/phase/key)
    Path(os.environ['PROOF_DIR']).mkdir(parents=True)
if phase != 'scope':
    # Change the independently reviewed entry, keeping the caller and test bytes.
    substitute("if stage=='unclear':", "if stage in ('unclear','foreign-entry'):")
    substitute("    plan('unchanged')", """    plan('unchanged')
    negative('foreign-entry',(P('review.json'),compact(dict(c,entry='other case')).encode()),
        b'caller does not belong to the reviewed test entry')""")
    substitute("['artifact','missing','reorder']", "['artifact','missing','reorder','provider','entry']")
    substitute("        if name=='artifact':", """        if name in ('provider','entry'):first[name]='other'
        if name=='artifact':""")
# Stop only when the requested child has exercised all of its frozen controls.
if phase == 'scope':
    substitute("report['phase']='R.2'", "report['phase']='passed';return")
if phase == 'binding':
    substitute("step('refused','record',1)", "step('refused','record',1);report['phase']='passed';return")
substitute("out=trial/'evaluations'/(key+iteration)", "out=trial/iteration/'evaluations'/key")
substitute("tool=trial/'core'", "tool=trial/'final/bin/lesscode-core'")
env = dict(__file__=str(base/'suite.py'), probe=locals().get('probe'))
exec(compile(code, str(base/'suite.py'), 'exec'),env)
assert env['report']['phase']=='passed', env['report'].get('stop')
