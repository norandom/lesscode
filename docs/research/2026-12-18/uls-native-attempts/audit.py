"""Replay the two reviewed call shapes and exercise refusal controls."""
import hashlib
import json
from pathlib import Path
import tarfile
from copy import deepcopy

assert __debug__
digest = lambda data: hashlib.sha256(data).hexdigest()
load = lambda f: json.loads(f.read_text())


def calls(py, rows, meta, source, test, fault):
    assert {row['attempt'] for row in rows} == {meta['attempt']}
    assert len({(row['pid'], row.get('threadId')) for row in rows}) == 1
    loaded = [[name, meta['files'][name]] for name in (source, test)]
    result = []
    if py:
        assert rows[0]['kind'] == 'test' and rows[-1]['kind'] == 'end'
        assert rows[0]['node'] == rows[-1]['node'] == test + '::SeekableTest::test_relative_seek'
        for row in rows[1:-1]:
            if row['kind'] == 'call':
                assert [row['source'], row['test']] == loaded and row['definition'] == 2941
                result.append([row['caller'], []])
            else:
                assert row['kind'] == 'state' and result
                result[-1][1].append([row['event'], row['line'], row['state']])
    else:
        scripts = {}
        for row in rows:
            if row['kind'] == 'loaded':
                assert row['script'] not in scripts
                scripts[row['script']] = [row['file'], row['sha']]
                continue
            assert row['kind'] == 'state' and row['method'] == 'enqueue'
            assert [scripts.get(row['script']), scripts.get(row['test'])] == loaded
            if not result or row['caller'] != result[-1][0]:
                result.append([row['caller'], []])
            result[-1][1].append([row['line'], row['state']])
        assert len(scripts) == 2
    if fault:
        # A Python profile return on exception is interpreted only with the pytest error.
        assert result == ([[3370, [[['relative_seek', 'call'], 2941, [None, 0, None]],
                                   [['relative_seek', 'return'], 2945, [None, 0, None]]]]]
                          if py else [[6, [[25, [False, False, 0, '🦄']], [28, [False, False, 0, '🦄']]]]])
    return result


def compare(d, ref, attempts, alternatives, cmd):
    lang = d.name[:2]
    py = lang == 'py'
    root = Path(lang + '-clean')
    source, test = ref['source'], ref['test']
    config, receipt = load(d/'config.json'), load(d/'receipt.json')
    inv, run = load(d/'inventory.json'), load(d/'run.json')
    review = receipt['review']
    assert run['status'] == 0 and not receipt['void'] and not receipt['incomplete']
    assert cmd == config['test'] == ['python', '/trial/probe.py', lang, d.name]
    assert digest(json.dumps(cmd, separators=(',', ':')).encode()) == review['test_command_sha256']
    assert config['expect_snapshot'] == inv['snapshot'] == review['snapshot']
    assert review['test_paths'] == [test] and review['source_files'] == [source]
    method = 'relative_seek' if py else 'enqueue'
    assert review['functions'] == {source:[method]} and not review['unexecuted']
    assert len(review['planned']) == len(receipt['mutants']) == 1
    plan = review['planned'][0]
    mutant = receipt['mutants'][0]
    assert all(mutant[k] == v for k,v in plan.items())
    assert plan['number'] == 1 and plan['operator'] == 'negate'
    assert not mutant['reused_from'] and mutant['class'] == 'killed'
    assert alternatives == [source]
    code = (root / test).read_text()
    if py:
        assert 'import more_itertools as mi' in code and 's = mi.seekable(iterable)' in code
        assert 'from .more import *' in (root/'more_itertools/__init__.py').read_text()
    else:
        assert "import Queue from './index.js'" in code and "test('.enqueue()'" in code
    src = (root/source).read_bytes()
    assert src == (root/('namesake.'+lang)).read_bytes()
    assert [digest(src),digest(code.encode())] == ref['loaded']
    assert receipt['source_files_sha256'] == {source:digest(src)}
    lines = src.decode().splitlines(True)
    pos, expr = (2942,'self._index is None') if py else (27,'this.#head')
    assert plan['site']['start_line'] == pos and plan['site']['text'] == expr
    lines[pos-1] = lines[pos-1].replace(expr, ('not ' if py else '!') + '(' + expr + ')')
    assert plan['sha256'] == digest(''.join(lines).encode())
    assert len(attempts) == 3 and len({m['attempt'] for m,_,_ in attempts}) == 3
    previous = run['start']
    records = []
    for idx, (m, rows, log) in enumerate(attempts):
        fault = idx == 1
        assert m['ticket'] == d.name and previous <= m['start'] < m['end'] <= run['end']
        previous = m['end']
        assert m['status'] == int(fault)
        required = ['pyproject.toml','more_itertools/__init__.py'] if py else ['package.json','package-lock.json']
        assert set(m['files']) == {source,test,'namesake.'+lang,*required}
        for path, sha in m['files'].items():
            base = digest((root/path).read_bytes())
            assert base == inv['files'][path]['sha256']
            assert sha == (plan['sha256'] if fault and path == source else base)
        effects = calls(py, rows, m, source, test, fault)
        if fault:
            assert 'TypeError' in log and ('more.py:2945' if py else 'index.js:28:20') in log
            assert effects != ref['calls']
        else:
            assert effects == ref['calls']
        records.append(dict(attempt=m['attempt'],status=m['status'],loaded=m['files'][source],calls=effects))
    return records


with tarfile.open('reference.tar.xz') as tar:
    refs = json.load(tar.extractfile('records.json'))
output = {}
for lang in ('py','js'):
    d, = Path('raw').glob(lang+'-*')
    ref = refs[lang+'-base']['record']
    inputs = []
    for path in d.glob('?'*32+'.json'):
        m = load(path)
        assert path.stem == m['attempt']
        rows = [json.loads(s) for s in path.with_suffix('.events').read_text().splitlines()]
        inputs.append((m, rows, path.with_suffix('.log').read_text()))
    inputs.sort(key=lambda i:i[0]['start'])
    cmd = load(d/'config.json')['test']
    source = ref['source']
    records = compare(d, ref, inputs, [source], cmd)
    bad = []
    for idx in range(3):
        for label in ('missing','namesake','mixed','stale','command','divergent'):
            changed = deepcopy(inputs)
            m,rows,_ = changed[idx]
            options,command = [source],cmd.copy()
            if label == 'missing':
                rows.remove(next(r for r in rows if r['kind']=='state'))
            elif label == 'namesake':
                if lang == 'py':
                    next(r for r in rows if r['kind']=='call')['source'][0] = 'namesake.py'
                else:
                    next(r for r in rows if r.get('file')==source)['file'] = 'namesake.js'
            elif label == 'mixed':
                rows[0]['attempt'] = inputs[(idx+1)%3][0]['attempt']
            elif label == 'stale':
                m['files'][source] = records[(idx+1)%2]['loaded']
            elif label == 'command':
                command[-1] += '-other'
            else:
                assert records[0]['calls'] != records[1]['calls']
                options.append('namesake.'+lang)
            try:
                compare(d,ref,changed,options,command)
            except AssertionError:
                bad.append([idx,label])
            else:
                raise RuntimeError([lang,idx,label])
    output[lang] = dict(ticket=d.name,records=records,refusals=bad,
                         gaps=['general dispatch','native effect reader','publication'])
    print(lang,[len(r['calls']) for r in records],len(bad))
Path('report.json').write_text(json.dumps(output,indent=2))
