"""Bind two reviewed caller shapes to current raw events. All claims remain partial."""
import copy
import hashlib
import json
from pathlib import Path

assert __debug__


def digest(data):
    return hashlib.sha256(data).hexdigest()


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def observe(lang, case, run, rows):
    py = lang == 'py'
    root = Path(lang + '-clean')
    source, test = ('more_itertools/more.py', 'tests/test_more.py') if py else ('index.js', 'test.js')
    callee = 'relative_seek' if py else 'enqueue'
    old, equal, fault = (('max(self._index + count, 0)', 'max(0, self._index + count)', 'min(self._index + count, 0)')
                         if py else ('this.#head = node;', 'this.#head = (node);', 'this.#head = undefined;'))
    new = dict(base=old, equal=equal, fault=fault, repair=old)[case]
    text = (root / source).read_text().replace(old, new)
    code = (root / test).read_text()
    hashes = [digest(s.encode()) for s in (text, code)]
    for name, sha in zip([source, test], hashes):
        need(run["files"][lang + '/' + name] == sha, 'stale source or test')
    if py:
        need('import more_itertools as mi' in code and 's = mi.seekable(iterable)' in code
             and 'from .more import *' in (root / 'more_itertools/__init__.py').read_text(), 'import path')
        start = code.index('def test_relative_seek(')
        end = code.index('\nclass ', start)
    else:
        need("import Queue from './index.js';" in code and 'const queue = new Queue();' in code, 'import path')
        start = code.index("test('.enqueue()'")
        end = code.index('});', start)
    lines = [n for n, line in enumerate(code[:end].splitlines(), 1)
             if n > code[:start].count('\n') and '.' + callee + '(' in line and 'test(' not in line]
    definitions = [n for n, line in enumerate(text.splitlines(), 1)
                   if line.strip().startswith(('def ' if py else '') + callee + '(')]
    need(len(definitions) == 1 and callee + '(' in (root / ('namesake.' + lang)).read_text(), 'declarations')
    need(rows and {r["attempt"] for r in rows} == {run["attempt"]}, 'attempt')
    need(len({(r["pid"], r.get("threadId")) for r in rows}) == 1, 'worker')
    calls = []
    if py:
        need(rows[0]['kind'] == 'test' and rows[-1]['kind'] == 'end'
             and rows[0]['node'] == rows[-1]['node'] == 'tests/test_more.py::SeekableTest::test_relative_seek', 'test entry')
        for r in rows[1:-1]:
            if r['kind'] == 'call':
                need(r['source'] == [source, hashes[0]] and r['test'] == [test, hashes[1]]
                     and r['definition'] == definitions[0], 'loaded path')
                calls.append([r['caller'], []])
            else:
                need(calls and r['kind'] == 'state', 'event')
                calls[-1][1].append([r['event'], r['line'], r['state']])
        for _, seq in calls:
            need([e[0] for e in seq] == [[callee, 'call'], ['seek', 'call'], ['seek', 'return'],
                                         [callee, 'return']], 'missing effect')
    else:
        scripts = {r['script']: [r['file'], r['sha']] for r in rows if r['kind'] == 'loaded'}
        for r in rows:
            if r['kind'] == 'loaded':
                continue
            need(r['method'] == callee and scripts.get(r['script']) == [source, hashes[0]]
                 and scripts.get(r['test']) == [test, hashes[1]], 'loaded path')
            if not calls or calls[-1][0] != r['caller']:
                calls.append([r['caller'], []])
            calls[-1][1].append([r['line'], r['state']])
        for _, seq in calls:
            positions = [n - definitions[0] for n, state in seq]
            need(positions in ([1, 7, 8, 11], [1, 4, 5, 11]), 'missing effect')
    expected = lines[:1] if py and case == 'fault' else lines
    need(expected and [n for n, _ in calls] == expected, 'caller')
    need(run['status'] == int(case == 'fault'), 'status')
    return dict(language=lang, attempt=run['attempt'], source=source, test=test, loaded=hashes,
                definition=definitions[0], calls=calls, status=run['status'],
                obligations=['general dispatch', 'ordinary plan', 'protection', 'publication'])


def verify(record, lang, case, run, rows, alternatives):
    need(len(alternatives) == 1, 'divergent dispatch')
    expected = observe(lang, case, run, rows)
    need(record == expected and alternatives == [expected['source']], 'unbound record')


def controls(record, lang, case, run, rows):
    decisions = {}
    for attack in ['ambiguous', 'namesake', 'missing', 'mixed', 'stale', 'complete']:
        candidate, meta, events = copy.deepcopy((record, run, rows))
        choices = [record['source']]
        if attack == 'ambiguous':
            choices.append('namesake.' + lang)
        if attack == 'namesake':
            item = next(r for r in events if r['kind'] == ('call' if lang == 'py' else 'loaded'))
            if lang == 'py':
                item['source'][0] = 'namesake.py'
            else:
                next(r for r in events if r.get('file') == 'index.js')['file'] = 'namesake.js'
        if attack == 'missing':
            events.remove(next(r for r in events if r['kind'] == 'state'))
        if attack == 'mixed':
            events[0]['attempt'] = 'different'
        if attack == 'stale':
            meta['files'][lang + '/' + record['source']] = '0' * 64
        if attack == 'complete':
            candidate['obligations'] = []
        try:
            verify(candidate, lang, case, meta, events, choices)
        except ValueError as exc:
            decisions[attack] = str(exc)
        else:
            raise AssertionError(attack)
    return decisions


results = {}
for lang in ['py', 'js']:
    for case in ['base', 'equal', 'fault', 'repair']:
        key = lang + '-' + case
        raw = Path('raw', key)
        meta = json.loads(raw.with_suffix('.json').read_text())
        rows = [json.loads(row) for row in raw.with_suffix('.events').read_text().splitlines()]
        rec = observe(lang, case, meta, rows)
        verify(rec, lang, case, meta, rows, [rec['source']])
        results[key] = dict(record=rec, refused=controls(rec, lang, case, meta, rows))
        calls = rec['calls']
        if case in ('equal', 'repair'):
            assert calls == results[lang + '-base']['record']['calls']
        if case == 'fault':
            assert calls != results[lang + '-base']['record']['calls']
            log = raw.with_suffix('.log').read_text()
            if lang == 'py':
                assert "'0' != '2'" in log and calls[0][1][1][-1][-1] == 0
            else:
                assert '- undefined' in log and "+ '🦄'" in log and calls[0][1][-1][1][:2] == [False, True]
        print(key, len(calls), 'calls and six refusals')
assert len({r['record']['attempt'] for r in results.values()}) == 8
Path('records.json').write_text(json.dumps(results, indent=2) + '\n')
