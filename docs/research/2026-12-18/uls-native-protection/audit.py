"""Separate actual native evidence from a reconstructed research history."""
import json
import tarfile
from hashlib import sha256
from pathlib import Path

assert __debug__
load = lambda f: json.loads(f.read_text())
digest = lambda data: sha256(data).hexdigest()
labels = ['reference','equivalent','alternative','refusal','retry','repair']


def observed(rows, meta, py, path, test, caller):
    assert {r['attempt'] for r in rows} == {meta['attempt']}
    assert len({(r['pid'],r.get('threadId')) for r in rows}) == 1
    expected = [[name,meta['files'][name]] for name in (path,test)]
    states = [r for r in rows if r['kind']=='state']
    if py:
        assert rows[0]['kind']=='test' and rows[-1]['kind']=='end'
        assert rows[0]['node']==rows[-1]['node']==test+'::test_relative_seek'
        call, = [r for r in rows if r['kind']=='call']
        assert [call['source'],call['test']]==expected and call['caller']==caller
        assert call['argument']==1 and call['definition']==2941
        assert [r['event'] for r in states]==[['relative_seek','call'],['seek','call'],
                                              ['seek','return'],['relative_seek','return']]
    else:
        scripts = {r['script']:[r['file'],r['sha']] for r in rows if r['kind']=='loaded'}
        assert len(scripts)==3 and [r['line'] for r in states]==[25,31,32,35]
        for r in states:
            assert r['method']=='enqueue' and r['caller']==caller
            assert [scripts[r['script']],scripts[r['test']]]==expected
    return [s['state'] for s in states]


def verify(lang, label, oracle, d, control=''):
    py = lang=='py'
    root = Path(lang+'-clean')
    source, other, test = (('more_itertools/more.py','more_itertools/namesake.py','tests/test_more.py')
                           if py else ('index.js','namesake.js','test.js'))
    config, selection = load(d/'config.json'),load(d/'selection.json')
    inv, run, receipt = [load(d/(name+'.json')) for name in ('inventory','run','receipt')]
    review = receipt['review']
    alt = int(label=='alternative')
    chosen = [source,other][alt]
    assert selection['choices']==[source,other] and selection['selected']==chosen
    assert selection['observer']==digest(Path('capture_worker.py' if py else 'watch.cjs').read_bytes())
    assert config['env']=={'ALTERNATE':str(alt)}
    assert config['test']==['python','/trial/probe.py',lang,d.name]
    assert digest(json.dumps(config['test'],separators=(',',':')).encode())==review['test_command_sha256']
    assert review['snapshot']==inv['snapshot']==config['expect_snapshot']
    assert review['source_files']==[chosen] and review['test_paths']==[test]
    expected = {key:oracle[name] for key,name in [(source,'source'),(test,'test'),(other,'alternate')]}
    if label=='equivalent':
        before,after = (('max(self._index + count, 0)','max(0, self._index + count)') if py
                        else ('this.#head = node;','this.#head = (node);'))
        expected[source] = digest((root/source).read_text().replace(before,after).encode())
    assert all(inv['files'][p]['sha256']==sha for p,sha in expected.items())
    assert receipt['source_files_sha256']=={chosen:expected[chosen]}
    failed = bool(oracle['status'])
    assert run['status']==(3 if failed else 0) and bool(receipt['void'])==failed
    assert review['unexecuted']==([1] if failed else [])
    assert len(receipt['mutants'])==int(not failed)
    plan, = review['planned']
    assert plan['number']==1 and plan['site']['file']==chosen
    if not failed:
        m, = receipt['mutants']
        assert m['class']=='killed' and not m['reused_from'] and all(m[k]==v for k,v in plan.items())
    attempts = sorted([load(f) for f in d.glob('?'*32+'.json')],key=lambda r:r['start'])
    assert len(attempts)==(2 if failed else 3)
    calls = []
    time = run['start']
    for i, meta in enumerate(attempts):
        assert meta['ticket']==d.name and time <= meta['start'] < meta['end'] <= run['end']
        time=meta['end']
        prefix = d/meta['attempt']
        rows = [json.loads(s) for s in prefix.with_suffix('.events').read_text().splitlines()]
        log=prefix.with_suffix('.log').read_text()
        assert {r['attempt'] for r in rows}=={meta['attempt']}
        if not failed and i==1:
            assert meta['status']==1 and meta['files'][chosen]==plan['sha256']
            assert 'TypeError' in log
            continue
        if control=='mixed':
            rows[0]['attempt']='other'
        if control=='missing':
            rows.remove(next(r for r in rows if r['kind']=='state'))
        if control=='test':
            meta['files'][test]='changed'
        assert all(meta['files'][p]==v for p,v in expected.items())
        actual = [source,other][1-alt] if control=='path' else chosen
        effects=observed(rows,meta,py,actual,test,oracle['caller'])
        assert effects==oracle['states'] and meta['status']==oracle['status']
        if failed:
            if py:
                assert ('assert 2 == 1' if label=='retry' else 'assert 0 == 1') in log
            else:
                assert 'undefined' in log and 'Difference:' in log
        calls.append(effects)
    return dict(ticket=d.name,receipt=digest((d/'receipt.json').read_bytes()),
                attempts=[m['attempt'] for m in attempts],status=run['status'],
                files=expected,start=run['start'],end=run['end'],states=calls[0],
                native_keys=sorted(receipt),review_keys=sorted(review))


def history(r, first, parent):
    assert first==r['refusal']['receipt'] and parent==r['retry']['receipt']
    assert r['refusal']['end'] < r['retry']['start'] < r['retry']['end'] < r['repair']['start']
    assert r['reference']['files']==r['alternative']['files']==r['repair']['files']
    assert r['reference']['states']==r['equivalent']['states']==r['repair']['states']
    assert r['reference']['states']!=r['alternative']['states']==r['refusal']['states']


results = {}
for lang in ('js','py'):
    with tarfile.open('oracle.tar.xz') as tar:
        refs=json.load(tar.extractfile('raw/'+lang+'-chain.json'))['runs']
    refs['equivalent']=refs['reference']
    ledger={}
    rejected=0
    for label in labels:
        d,=Path('raw').glob(lang+'-'+label+'-*')
        args=(lang,label,refs[label],d)
        ledger[label]=verify(*args)
        for ctrl in ['mixed','missing','test','path']:
            try:
                verify(*args,control=ctrl)
            except AssertionError:
                rejected+=1
            else:
                raise RuntimeError([lang,label,ctrl])
    assert len({a for run in ledger.values() for a in run['attempts']})==15
    first,parent=[ledger[label]['receipt'] for label in ('refusal','retry')]
    history(ledger,first,parent)
    for wrong in [(parent,parent),(first,first)]:
        try:
            history(ledger,*wrong)
        except AssertionError:
            rejected+=1
        else:
            raise RuntimeError(wrong)
    native=ledger['repair']
    data=Path('raw',native['ticket'],'receipt.json').read_text()
    assert all(r['receipt'] not in data and r['ticket'] not in data for r in [ledger['retry'],ledger['refusal']])
    results[lang]=dict(ledger=ledger,refused=rejected,unresolved='withheld',
                       reconstructed=[first,parent],native_history='absent')
    print(lang,rejected,results[lang]['native_history'])
Path('report.json').write_text(json.dumps(results,indent=2))
