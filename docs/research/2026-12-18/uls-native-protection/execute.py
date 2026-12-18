"""Choose both import targets before running a protected baseline."""
import ast
import hashlib
import json
from pathlib import Path
import secrets
import subprocess
import sys
import time
import inputs as fixture

lang = sys.argv[1]
py = lang == 'py'
root = Path('/trial') / lang
source, test, other = fixture.source, fixture.test, fixture.alternate
function = 'relative_seek' if py else 'enqueue'
actual = 'python' if py else 'javascript'
core = ['/trial/core', 'deconvolute']
(root/other).write_text(fixture.fault)
(root/test).write_text(fixture.protected)
equivalent = fixture.original.replace(fixture.old, 'max(0, self._index + count)' if py else 'this.#head = (node);')
assert equivalent != fixture.original


def paths(inv):
    code = (root/test).read_text()
    if py:
        nodes = ast.walk(ast.parse(code))
        imports = {alias.asname: n.module for n in nodes if isinstance(n, ast.ImportFrom)
                   for alias in n.names if alias.name == 'seekable'}
        assert 'import more_itertools as mi' in code and 'cls = alternate if os.environ' in code
        assert 's = cls([0, 1, 2])' in code
        package = (root/'more_itertools/__init__.py').read_text()
        exports = [n.module for n in ast.parse(package).body if isinstance(n, ast.ImportFrom)
                   and n.level == 1 and n.names[0].name == '*']
        found = [f'more_itertools/{m}.py' for m in exports
                 if 'class seekable:' in (root/f'more_itertools/{m}.py').read_text()]
        found.append(imports['alternate'].replace('.', '/') + '.py')
    else:
        deps = inv['files'][test]['modules']['dependencies']
        found = [item['target'] for item in deps if item['kind']=='default' and item['target']]
        assert "import Queue from './index.js'" in code and "import Other from './namesake.js'" in code
        assert "new (process.env.ALTERNATE === '1' ? Other : Queue)()" in code
    assert found == [source, other], found
    for name in found:
        assert name in inv['files'] and function+'(' in (root/name).read_text()
    return found


def run(label, text):
    (root/source).write_text(text)
    ticket = lang + '-' + label + '-' + secrets.token_hex(8)
    out = Path('raw') / ticket
    out.mkdir()
    data = subprocess.check_output(core + ['inventory','--root',str(root),'--lang',actual,'--file',source],timeout=30)
    (out/'inventory.json').write_bytes(data)
    inv = json.loads(data)
    choices = paths(inv)
    alt = int(label == 'alternative')
    plan = dict(choices=choices,selected=choices[alt],observer=hashlib.sha256(
        Path('capture_worker.py' if py else 'watch.cjs').read_bytes()).hexdigest())
    (out/'selection.json').write_text(json.dumps(plan))
    config = dict(language=actual,source_root=str(root),files=[choices[alt]],functions={choices[alt]:[function]},
                  expect_snapshot=inv['snapshot'],test_paths=[test],timeout_ceiling_s=90,timeout_floor_s=90,
                  test=['python','/trial/probe.py',lang,ticket],env={'ALTERNATE':str(alt)})
    (out/'config.json').write_text(json.dumps(config))
    cmd = core+['run','--config',str(out/'config.json'),'--workers','1','--only','1',
                '--work','/trial/work-'+ticket,'--out',str(out/'receipt.json'),'--no-reuse']
    start = time.time()
    p = subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=150)
    (out/'run.log').write_bytes(p.stdout)
    (out/'run.json').write_text(json.dumps(dict(command=cmd,start=start,end=time.time(),status=p.returncode)))
    expected = 3 if label in ('alternative','refusal','retry') else 0
    print(ticket, p.returncode, flush=True)
    assert p.returncode == expected and (out/'receipt.json').exists(),p.stdout[-500:]
    assert (root/test).read_text() == fixture.protected


for label,text in [('reference',fixture.original),('equivalent',equivalent),('alternative',fixture.original),
                   ('refusal',fixture.fault),('retry',fixture.intervening),('repair',fixture.original)]:
    run(label,text)
