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
assert project=='java' and ordinal in ('2','3')
assert '2 passed' in (root/'preflight.log').read_text()
folder=root/'worker-log'/(project+ordinal)
folder.mkdir(parents=True)
os.environ['PROOF_DIR']=str(folder)
code=suite.decode().replace("'probe.py']+extra[k]","'probe.py','validators.py']+extra[k]")
code=code.replace('shutil.copy(here/f,f)',"shutil.copy((baseline if f=='loads.cjs' else here.parent/'uls-worker-proof')/f,f)")
previous="[0,'NullPointerException',0]"
assert code.count(previous)==1
code=code.replace(previous,"[5,'NullPointerException',5]")
code=code.replace("assert differing!=good", "assert differing=="+previous+" and differing!=good")
exec(compile(code,str(baseline/'suite.py'),'exec'))
