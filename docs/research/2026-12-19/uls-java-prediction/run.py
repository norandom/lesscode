"""Reuse the frozen selection, mutations, independent states, refusal and replay checks."""
import hashlib,os,sys
from pathlib import Path
assert __debug__
root=Path('/trial')
baseline=Path(__file__).parent.parent/'uls-native-route'
suite=(baseline/'suite.py').read_bytes()
assert hashlib.sha256(suite).hexdigest()=='a8d24de0ef9e517b94d4c64bc23f619fc54a119cd1ccf20b6087e09973d6620f'
assert hashlib.sha256((root/'core').read_bytes()).hexdigest()=='b2af20ae892bce9064d6f5547ad0ff3609f3a5800bb93543dc323d018a96011f'
project,ordinal=sys.argv[1:]
assert project=='java' and ordinal=='3'
assert '2 passed' in (root/'preflight.log').read_text()
folder=root/'worker-log'/(project+ordinal)
folder.mkdir(parents=True)
os.environ['PROOF_DIR']=str(folder)
code=suite.decode().replace("'probe.py']+extra[k]","'probe.py','validators.py']+extra[k]")
code=code.replace('shutil.copy(here/f,f)',"shutil.copy((baseline if f=='loads.cjs' else trial/'R431/frozen1')/f,f)")
previous="[0,'NullPointerException',0]"
assert code.count(previous)==1
code=code.replace(previous,"[5,'NullPointerException',5]")
code=code.replace("assert differing!=good", "assert differing=="+previous+" and differing!=good")
for name,expected in {
    "probe.py": "b955e6daa6b4932a511cc8274d9b4e782b6de9e40d8b568f780efff0babf93bc",
    "validators.py": "ed6ca514d5c9be14587d2f8dc7635b8d9709bfe45ed231afa8656412702cb0bf"
}.items():
    assert hashlib.sha256((root/'R431/frozen1'/name).read_bytes()).hexdigest()==expected
bundle="str(out/'history.bundle'),'main'"
assert code.count(bundle)==1
code=code.replace(bundle,"str(out/'history.bundle'),'refs/heads/main'")
exec(compile(code,str(baseline/'suite.py'),'exec'))
