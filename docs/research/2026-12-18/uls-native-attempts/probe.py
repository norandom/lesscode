"""Run as the configured project test in the native disposable copy."""
import hashlib
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import time

lang, ticket = sys.argv[1:]
py = lang == 'py'
source, test, context = (('more_itertools/more.py', 'tests/test_more.py',
                          ['more_itertools/__init__.py', 'pyproject.toml'])
                         if py else ('index.js', 'test.js', ['package.json', 'package-lock.json']))
attempt = secrets.token_hex(16)
out = Path('/trial/raw') / ticket
prefix = out / attempt
names = [source, test, 'namesake.' + lang] + context
files = {p: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in names}
env = dict(os.environ, ATTEMPT=attempt, EVENTS=str(prefix) + '.events')
if py:
    env.update(PYTHONPATH='/trial:/trial/pip', PYTHONDONTWRITEBYTECODE='1')
    args = ['python', '-m', 'pytest', test + '::SeekableTest::test_relative_seek',
            '-p', 'capture_worker', '-n', '2', '-q']
else:
    env.update(NODE_OPTIONS='--require=/trial/watch.cjs')
    args = ['/trial/bin/node', '/trial/node_modules/ava/cli.js', 'test.js', '--match=.enqueue()']
start = time.time()
p = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, timeout=85)
prefix.with_suffix('.log').write_bytes(p.stdout)
prefix.with_suffix('.json').write_text(json.dumps(dict(ticket=ticket, attempt=attempt, files=files,
    args=args, start=start, end=time.time(), status=p.returncode, cwd=os.getcwd()), indent=2))
sys.stdout.buffer.write(p.stdout)
sys.exit(p.returncode)
