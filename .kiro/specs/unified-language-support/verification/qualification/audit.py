"""Cross-check published attempts, independent upstream inputs and fresh replay witnesses."""
from pathlib import Path
import json, hashlib, subprocess
assert __debug__
home=Path('/trial')
final=home/'final'
engine=hashlib.sha256((final/'bin/lesscode-core').read_bytes()).hexdigest()
def load(path):
    return json.loads(path.read_bytes())
def git(repo,rev,source):
    return subprocess.check_output(['git','show',rev+':'+source],cwd=repo)
def sha(data):
    return hashlib.sha256(data).hexdigest()
def published(repo,doc,ledger):
    assert doc['plan']['engine']==engine and doc['invocation']['status']=='complete'
    assert not doc['open'] and doc['observations']['base']['calls'][0]['states']==doc['observations']['step']['calls'][0]['states']
    line,=(repo/ledger).read_bytes().splitlines()
    assert json.loads(line)['run']==doc['run']
    return dict(run=doc['run'],revision=doc['plan']['candidate'],ledger=sha(line),controls=len(doc.get('controls',{})))
results={}
upstream=load(home/'upstream/results.json')
for lang in ['py','js']:
    cases=results[lang]={}
    for path,name in [('fixed-unchanged','unchanged'),('fixed-equivalent','equivalent'),('originals','repair')]:
        repo=final/path/lang
        d=load(repo/'evidence')
        row=cases[name]=published(repo,d,'ledger')
        plan=d['plan']
        assert (plan['base_source']==plan['step_source'])==(name!='equivalent')
        source=plan['contract']['source']
        row['source']=sha(git(repo,row['revision'],source))
        expected=upstream[lang]['unchanged' if name=='repair' else name]['source']
        if name=='equivalent' and lang=='js':
            expected=(home/'upstream/js/rename.stdout').read_text().splitlines()[-1]
        assert row['source']==expected
        assert 'guard verified' in (final/(('real' if name=='repair' else path)+'-'+lang+'.log')).read_text()
    assert len(d['controls'])==2
    for stage in ['fault','second']:
        fault=load(final/'originals'/(lang+'-'+stage+'.check'))
        assert fault['run'] in d['controls']
        a,b=[fault['observations'][arm]['calls'][0]['states'] for arm in ['base','step']]
        idx=next(i for i,(l,r) in enumerate(zip(a,b)) if l!=r)
        assert idx==fault['first']
        file=sha(git(repo,fault['plan']['candidate'],source))
        if stage=='fault':assert file==upstream[lang]['fault']['source']
        cases[stage]=dict(run=fault['run'],source=file,input=plan['contract']['input'],first=idx,expected=a[idx],observed=b[idx])
    fresh=final/('replay-'+lang)/'fresh'
    new=load(fresh/'evidence')
    cases['replayed']=published(fresh,new,'ledger')
    assert new['run']!=d['run'] and len(new['controls'])==2 and not set(new['controls']).intersection(d['controls'])
    log=(final/('replay-'+lang+'.log')).read_text()
    assert all(label in log for label in ['unselected guard 1','partial record 1','partial guard 1','repair guard 0',lang+' 1 main: refused: stale or invalid attempt selection'])
for lang in ['rust','java','python','typescript','javascript']:
    repo=final/'controls'/lang/'repo'
    d=load(repo/'.kiro/specs/meter/evidence.json')
    row=results[lang]=published(repo,d,'.kiro/steps/ledger.jsonl')
    assert row['controls']==2 and 'guard verified' in (final/'controls'/(lang+'.log')).read_text()
repeated=load(final/'repeated.json')
assert repeated['engine']==engine and len(repeated['arms'])==10
rows={k:dict(result=v['result'],run=v['run']) for k,v in repeated['arms'].items()}
print(json.dumps(dict(engine=engine,histories=results,crossing=rows),indent=2))
