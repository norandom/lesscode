"""Audit from the unpacked local trial, independent of the Rust recomputation."""
import hashlib
import json
from pathlib import Path
assert __debug__
def sha(b):
    return hashlib.sha256(b).hexdigest()
def digest(value):
    return sha(json.dumps(value,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode())
def read(p):
    return json.loads(p.read_bytes())
all_ids=set()
def examine(lang):
    dst=Path(lang+'-results')
    workers=runs=references=0
    oracle=read(Path('oracle.json'))[lang]
    calls=[json.loads(line) for line in (dst/'calls.jsonl').read_text().splitlines()]
    readers=[x for x in calls if x[0][2] in ('record','guard')]
    assert len(readers)<=90
    ids={}
    stopped=lang=='py' and not (dst/'partial.evidence').exists()
    if stopped:
        assert 'AssertionError' in Path('py-resume.log').read_text()
        assert readers[-1][0][2]=='guard' and readers[-1][3]==0
        assert len(readers)==3
    labels=('fault','second','first') if stopped else ('fault','second','partial','first','final')
    for label in labels:
        doc=read(dst/(label+'.evidence'))
        seal=read(dst/(label+'.expected.json'))
        verdict=read(dst/(label+'.verdict'))
        inv=doc['invocation']
        run=seal['run']
        assert run not in all_ids
        all_ids.add(run)
        ids[label]=run
        assert run==inv['run']==verdict['comparison']['run']
        assert digest(doc['plan'])==seal['plan_sha256']==verdict['comparison']['plan_sha256']
        assert digest(doc)==verdict['manifest_sha256']
        if label in ('fault','second'):
            assert seal['status']=='refused'
            w=doc['witness']
            assert w==seal['handoff'] and w['id']==run and w['root']==ids['fault']
            assert w['before']==oracle[1]['states'] and w['after']!=w['before']
            assert w['first_difference']==next(i for i,(a,b) in enumerate(zip(w['before'],w['after'])) if a!=b)
        else:
            assert doc['history']['first']['id']==ids['fault']
            assert doc['history']['latest']['id']==ids['second']==seal['prior_refusal']
            assert doc['plan']['step']==doc['plan']['base']
        if label in ('first','final'):
            assert seal['status']=='complete' and inv['status']=='complete' and inv['open']==[]
            row=read(Path('py/ledger') if stopped else dst/(label+'.ledger'))
            assert row['run']==run and row['manifest_sha256']==seal['manifest_sha256']==digest(doc)
            assert row['verdict_sha256']==seal['verdict_sha256']==digest(verdict)
        if label=='partial':
            assert seal['status']=='incomplete' and inv['status']=='partial'
            assert len(inv['open'])==1 and 'state' in inv['open'][0]['reason']
            assert seal['handoff']==dict(manifest=digest(doc),verdict=digest(verdict))
        assert set(doc['observations'])==({'base','step','upstream'} if label=='fault' else {'base','step'})
        for side,arm in doc['observations'].items():
            runs+=1
            ticket=run+'-'+side
            raw=Path('raw')/ticket
            receipt=read(raw/'receipt.json')
            worker=arm['worker']
            assert worker==receipt['review']['worker']
            assert worker['selection']['ticket']==ticket
            assert worker['selection']['expected']==oracle[int(side!='upstream')]
            assert worker['selection']['choice']==0
            failed=side=='step' and label in ('fault','second')
            missing=side=='step' and label=='partial'
            assert arm['exit']==(3 if failed else 2 if missing else 0)
            if failed:assert receipt['review']['unexecuted']==[1]
            else:assert receipt['counts_by_class']=={'killed':1}
            events=list(raw.glob('*.events'))
            assert len(events)==(2 if failed else 3)
            for path in events:
                detail=read(path.with_suffix('.json'))
                assert detail['ticket']==ticket and detail['attempt']==path.stem
                assert 0<detail['end']-detail['start']<=90
                assert path.stem not in all_ids
                all_ids.add(path.stem)
                workers+=1
            if side=='upstream':continue
            summary=inv['sides'][side]
            refs=summary['references']
            calls_here=worker['invocations']
            assert len(calls_here)==len(refs)==(0 if missing else len(events))
            for i,(ref,call) in enumerate(zip(refs,calls_here)):
                for key in ('loaded','effects'):
                    field='states' if key=='effects' else 'loaded'
                    assert ref[key]==f'/{side}/worker/invocations/{i}/{field}'
                    assert digest(call[field])==ref[key+'_sha256']
                    references+=1
                path=raw/call['attempt']
                assert sha(path.with_suffix('.events').read_bytes())==call['events_sha256']
                assert sha(path.with_suffix('.log').read_bytes())==call['log_sha256']
                assert call['test'][1]==doc['plan']['tests']
                if not call['mutated']:
                    assert call['loaded'][1]==doc['plan'][side]
                    assert (call['states']==oracle[1]['states'])!=failed
    assert runs<=14
    print(lang,runs,'runs',workers,'workers',references,'references',len(readers),'readers')
    if stopped:
        print('STOP: Python assertion at first guard. No subsequent Python controls credited.')
        return
    for op in ('record','guard'):
        group=[x for x in readers if x[0][2]==op]
        assert all(x[3] in [0,1] for x in group)
        assert sum(x[3]==0 for x in group)==(4 if op=='record' else 2)
        extra=int((dst/'placeholder.ledger').exists())
        assert sum(x[3]==1 for x in group)==9+extra
        assert sum('partial observation has open obligations' in x[4] for x in group)==1+extra*(op=='record')
        assert sum('ledger was rewritten' in x[4] for x in group)==extra*(op=='guard')
for lang in ['js','py']:examine(lang)
