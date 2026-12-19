"""Run the upstream JS suite on the exact equal-size equivalent used for publication."""
from pathlib import Path
import hashlib, shutil, subprocess
assert __debug__
home=Path('/trial')
repo=home/'upstream/js/rename'
shutil.copytree(home/'projects/sources/js',repo)
source=(home/'final/fixed-equivalent/js/index.js').read_bytes()
assert source.replace(b'queuedNode',b'node')==(repo/'index.js').read_bytes()
(repo/'index.js').write_bytes(source)
subprocess.run(['/trial/rt/node','/trial/node_modules/ava/cli.js','test.js'],cwd=repo,check=True,timeout=180)
assert (repo/'index.js').read_bytes()==source
print(hashlib.sha256(source).hexdigest())
