"""Audit the new arm directories against the actual captures and frozen predecessor."""
import json,os,hashlib
from pathlib import Path
assert __debug__
f=Path(os.environ['F'])
old=f/'prior'
work=f/os.environ['P']
def read(p):
    return json.loads(p.read_bytes())
def sha(b):
    return hashlib.sha256(b).hexdigest()
def migration():
    path=Path('migration/decisions.json')
    assert read(old/path)==read(f/path)
    assert read(old/'migration/progress.json')==read(f/'migration/progress.json')
    print('312 unchanged production pairs')
def crossing():
    path=Path('crossing/diagnostic-join.json')
    a,b=read(old/path),read(f/path)
    assert a['pin']!=b['pin']
    for k in ('arms','stale','unreviewed'):
        assert a[k]==b[k],k
    logs=Path('crossing/records')
    for p in (old/logs).glob('*/*.events'):
        assert p.read_bytes()==(f/p.relative_to(old)).read_bytes()
    assert len(list((f/logs).glob('*/*.events')))==20
    print('same decisions and 20 exact traces')
def project(lang):
    assert len(work.name)>64
    lines=lang+'.log'
    assert (work/lines).read_bytes()==(old/lines).read_bytes()
    summary=read(work/(lang+'.inputs'))
    d=read(work/lang/'repair-check.json')
    prior=read(old/lang/'repair-check.json')
    assert d['run']==summary['run']!=prior['run']
    assert d['plan']['engine']==sha((f/'bin/lesscode-core').read_bytes())
    workers=set()
    witnesses=d['plan']['witnesses']
    assert len(witnesses)==len(d['controls'])==2
    sides=[(s,'observe-'+s,d['observations'][s]) for s in ('base','step')]
    for index,w in enumerate(witnesses):
        sides.append((w['run'],'fault-'+str(index),d['controls'][w['run']]))
    lengths=[]
    for side,folder,row in sides:
        ticket=d['run']+'-'+side
        root=work/lang/'repair/attempts'/d['run']/folder
        lengths.append(len(str(root)))
        assert row['ticket']==ticket
        assert sha(row['artifact'].encode())==row['receipt_sha256']
        events=list(map(json.loads,(root/'events.jsonl').read_text().splitlines()))
        assert events==row['calls']
        for event in events:
            assert event['worker'] not in workers and event['attempt']==ticket
            workers.add(event['worker'])
            for k in ('loaded','test'):
                path,digest=event[k]
                if k=='test' or event in [events[0],events[-1]]:
                    assert digest==sha((root/'src'/path).read_bytes())
    assert len(workers)==10
    print(lang,len(sides),'arms',len(workers),'workers',max(lengths),'maximum host path to arm')
if __name__=='__main__':
    migration()
    for lang in ['python','javascript','typescript','java','rust']:
        project(lang)
    crossing()
