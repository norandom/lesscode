"""Use the real inventory, pack, review and run on the original project."""
from pathlib import Path
import json
import secrets
import subprocess
import sys
import time

lang = sys.argv[1]
py = lang == 'py'
source, test, function = (('more_itertools/more.py', 'tests/test_more.py', 'relative_seek')
                          if py else ('index.js', 'test.js', 'enqueue'))
ticket = lang + '-' + secrets.token_hex(8)
out = Path('/trial/raw') / ticket
out.mkdir()
root = Path('/trial') / lang
core = ['/trial/core', 'deconvolute']
actual = 'python' if py else 'javascript'
data = subprocess.check_output(core + ['inventory', '--root', str(root), '--lang', actual,
                                       '--file', source], timeout=30)
inventory = json.loads(data)
(out / 'inventory.json').write_bytes(data)
assert 'test' in inventory['files'][test]['roles']
assert 'namesake.' + lang in inventory['files']
config = dict(language=actual, source_root=str(root), files=[source], functions={source:[function]},
              expect_snapshot=inventory['snapshot'], test_paths=[test], timeout_ceiling_s=90,
              timeout_floor_s=90, test=['python', '/trial/probe.py', lang, ticket])
(out / 'config.json').write_text(json.dumps(config, indent=2))
cmd = core + ['run', '--config', str(out / 'config.json'), '--workers', '1', '--only', '1',
              '--work', '/trial/work-' + ticket, '--out', str(out / 'receipt.json'), '--no-reuse']
start = time.time()
p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=180)
(out / 'run.log').write_bytes(p.stdout)
(out / 'run.json').write_text(json.dumps(dict(command=cmd,start=start,end=time.time(),status=p.returncode)))
print(ticket, p.returncode, p.stdout.decode()[-420:])
sys.exit(p.returncode)
