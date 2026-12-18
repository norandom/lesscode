from hashlib import sha256
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import time

assert __debug__
lang = sys.argv[1]
py = lang == 'py'
root = Path(lang)
clean = Path(lang + '-clean')
source = 'more_itertools/more.py' if py else 'index.js'
alternate = 'more_itertools/namesake.py' if py else 'namesake.js'
test = 'tests/test_more.py' if py else 'test.js'
target = root / source
check = root / test
original = (clean / source).read_text()
upstream = (clean / test).read_text()
old, broken, retry = (('max(self._index + count, 0)', '0 if count == 1 else max(self._index + count, 0)',
                       '2 if count == 1 else max(self._index + count, 0)') if py else
                      ('this.#head = node;', 'this.#head = value === undefined ? undefined : node;',
                       'this.#head = value === undefined ? null : node;'))
assert original.count(old) == 1
fault = original.replace(old, broken)
intervening = original.replace(old, retry)
added = """
def test_relative_seek():
    import os
    from more_itertools.namesake import seekable as alternate
    cls = alternate if os.environ['ALTERNATE'] == '1' else mi.seekable
    s = cls([0, 1, 2])
    s.relative_seek(1)
    assert next(s) == 1
""" if py else ("\nimport Other from './namesake.js';\n" +
                Path("added-test.js").read_text().replace("new Queue()", "new (process.env.ALTERNATE === '1' ? Other : Queue)()"))
protected = upstream + '\n' + added
image = Path('images.txt').read_text().splitlines()[0 if py else 1]
ledger = {}


def digest(text):
    return sha256(text.encode()).hexdigest()


def execute(label, text, suite, expect, alt=False):
    target.write_text(text)
    name = lang + '-' + label
    path = Path('raw', name)
    attempt = secrets.token_hex(16)
    args = ['docker', 'run', '--rm', '--network=none', '--cpus=2', '--memory=2g',
            '-u', f'{os.getuid()}:{os.getgid()}', '-v', f'{Path.cwd()}:/trial',
            '-w', '/trial/' + lang, '-e', 'HOME=/tmp', '-e', 'ATTEMPT=' + attempt,
            '-e', 'ALTERNATE=' + str(int(alt)), '-e', f'EVENTS=/trial/{path}.events']
    if py:
        args += ['-e', 'PYTHONPATH=/trial:/trial/pip', '-e', 'PYTHONDONTWRITEBYTECODE=1',
                 image, 'python', '-m', 'pytest', '-n', '2', '-q']
        args += ['tests'] if suite else ['-p', 'capture_worker', 'tests/test_more.py::test_relative_seek']
    elif suite:
        args += [image, 'npm', 'test']
    else:
        args += ['-e', 'NODE_OPTIONS=--require=/trial/watch.cjs', image, 'node',
                 'node_modules/ava/cli.js', 'test.js', '--match=undefined occupancy']
    before = [digest(p.read_text()) for p in (target, check, root / alternate)]
    start = time.time()
    p = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
    log = p.stdout.decode()
    path.with_suffix('.log').write_bytes(p.stdout)
    run = dict(attempt=attempt, command=args, status=p.returncode, start=start, end=time.time(),
               source=before[0], test=before[1], alternate=before[2], output=sha256(p.stdout).hexdigest())
    path.with_suffix('.json').write_text(json.dumps(run, indent=2))
    print(name, p.returncode, flush=True)
    assert p.returncode == expect and before == [digest(p.read_text()) for p in (target, check, root / alternate)]
    ledger[label] = run
    if suite:
        return
    events = path.with_suffix('.events')
    rows = [json.loads(row) for row in events.read_text().splitlines()]
    assert rows and {r['attempt'] for r in rows} == {attempt} and len({r['pid'] for r in rows}) == 1
    chosen = alternate if alt else source
    stamp = [chosen, before[2 if alt else 0]]
    states = [r for r in rows if r['kind'] == 'state']
    assert len(states) == 4 and check.read_text() == protected
    if py:
        calls = [r for r in rows if r['kind'] == 'call']
        assert len(calls) == 1 and calls[0]['source'] == stamp and calls[0]['test'] == [test, before[1]]
        caller = calls[0]['caller']
        assert 's.relative_seek(1)' in protected.splitlines()[caller - 1]
        assert [r['event'] for r in states] == [['relative_seek','call'],['seek','call'],
                                               ['seek','return'],['relative_seek','return']]
        if expect:
            assert ('assert 2 == 1' if label == 'retry' else 'assert 0 == 1') in log
    else:
        loaded = {r['script']: [r['file'], r['sha']] for r in rows if r['kind'] == 'loaded'}
        assert all(loaded[r['script']] == stamp and loaded[r['test']] == [test, before[1]] for r in states)
        assert [r['line'] for r in states] == [25,31,32,35]
        caller = states[0]['caller']
        assert 'occupied.enqueue(undefined)' in protected.splitlines()[caller - 1]
        if expect:
            assert 'undefined' in log and 'Difference:' in log
    run.update(events=sha256(events.read_bytes()).hexdigest(), states=[r['state'] for r in states],
               caller=caller, loaded=stamp)


def accept(parent, first, final):
    return (first == ledger['refusal']['attempt'] and parent == ledger['retry']['attempt']
            and ledger['refusal']['status'] == ledger['retry']['status'] == 1
            and final['status'] == 0 and final['test'] == ledger['refusal']['test']
            and final['states'] == ledger['reference']['states']
            and final['loaded'] == ledger['reference']['loaded'])


assert check.read_text() == upstream
(root / alternate).write_text(fault)
execute('baseline', original, True, 0)
execute('survivor', fault, True, 0)
check.write_text(protected)
execute('reference', original, False, 0)
execute('alternative', original, False, 1, True)
assert ledger['alternative']['states'] != ledger['reference']['states']
assert ledger['alternative']['source'] == ledger['reference']['source']
assert ledger['alternative']['test'] == ledger['reference']['test']
def resolve(paths):
    return 'withheld' if len({json.dumps(x['states']) for x in paths}) != 1 else 'agree'
assert resolve([ledger['alternative'], ledger['reference']]) == 'withheld'
execute('refusal', fault, False, 1)
assert ledger['refusal']['states'] == ledger['alternative']['states']
execute('retry', intervening, False, 1)
assert target.read_text() == intervening
execute('repair', original, False, 0)
first, parent = ledger['refusal']['attempt'], ledger['retry']['attempt']
assert not accept(first, first, ledger['repair'])
assert not accept(parent, parent, ledger['repair'])
assert accept(parent, first, ledger['repair'])
execute('protected', original, True, 0)
assert len({r['attempt'] for r in ledger.values()}) == 8
Path('raw',lang+'-chain.json').write_text(json.dumps(dict(runs=ledger, first=first, parent=parent,
    unresolved='withheld', wrong_parent='refused', wrong_origin='refused', repair='matched'), indent=2))
