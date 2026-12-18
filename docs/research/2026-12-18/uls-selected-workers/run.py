import hashlib
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import time

assert __debug__
lang, case = sys.argv[1:]
py = lang == 'py'
source = 'more_itertools/more.py' if py else 'index.js'
test = 'tests/test_more.py' if py else 'test.js'
root = Path(lang)
clean = Path(lang + '-clean')
old, equiv, fault = (('max(self._index + count, 0)', 'max(0, self._index + count)', 'min(self._index + count, 0)')
                     if py else ('this.#head = node;', 'this.#head = (node);', 'this.#head = undefined;'))
original = (clean / source).read_text()
assert original.count(old) == 1
assert (root / test).read_bytes() == (clean / test).read_bytes()
new = dict(base=old, equal=equiv, fault=fault, repair=old)[case]
if case == 'repair':
    assert (root / source).read_text() == original.replace(old, fault)
(root / source).write_text(original.replace(old, new))
attempt = secrets.token_hex(16)
prefix = 'raw/' + lang + '-' + case
observer = 'capture_worker.py' if py else 'watch.cjs'
files = [root / source, root / test, root / ('namesake.' + lang), Path(observer),
         root / ('more_itertools/__init__.py' if py else 'package.json'),
         root / ('pyproject.toml' if py else 'package-lock.json')]


def hashes():
    return {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}


before = hashes()
image = Path('images.txt').read_text().splitlines()[0 if py else 1]
args = ['docker', 'run', '--rm', '--network=none', '--cpus=2', '--memory=2g',
        '-u', f'{os.getuid()}:{os.getgid()}', '-v', f'{Path.cwd()}:/trial',
        '-w', '/trial/' + lang, '-e', 'HOME=/tmp', '-e', 'ATTEMPT=' + attempt,
        '-e', 'EVENTS=/trial/' + prefix + '.events']
if py:
    args += ['-e', 'PYTHONPATH=/trial:/trial/pip', '-e', 'PYTHONDONTWRITEBYTECODE=1',
             image, 'python', '-m', 'pytest', 'tests/test_more.py::SeekableTest::test_relative_seek',
             '-p', 'capture_worker', '-n', '2', '-q']
else:
    args += ['-e', 'NODE_OPTIONS=--require=/trial/watch.cjs', image,
             'node', 'node_modules/ava/cli.js', 'test.js', '--match=.enqueue()']
assert not Path(prefix + '.events').exists()
start = time.time()
p = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=90)
Path(prefix + '.log').write_bytes(p.stdout)
Path(prefix + '.json').write_text(json.dumps(dict(attempt=attempt, command=args, status=p.returncode,
    start=start, end=time.time(), files=before), indent=2))
assert before == hashes()
assert p.returncode == int(case == 'fault'), (lang, case, p.returncode)
assert Path(prefix + '.events').stat().st_size
print(lang, case, p.returncode, flush=True)
