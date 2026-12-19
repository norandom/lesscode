"""Audit only genuine completed paths and separate early schema controls."""
import sys
import os
import json
from pathlib import Path
assert __debug__
home=Path.cwd()
kit=Path(__file__).resolve().parent
s=(kit.parent/'uls-selected-publication/audit.py').read_text()
s=s[:s.index('for lang in [')].replace("'second','partial','first','final'", "'second','equivalent','partial','first','final'")
s=s.replace("if label in ('first','final'):", "if label in ('equivalent','first','final'):")
s=s.replace("assert doc['plan']['step']==doc['plan']['base']", "assert (doc['plan']['step']==doc['plan']['base'])==(label!='equivalent')")
s=s.replace("readers=[x for x in calls", "readers=[x for x in calls[2:]")
s=s.replace("(4 if op=='record' else 2)","(6 if op=='record' else 3)")
s=s.replace("==9+extra","==9+extra+(op=='record')")
s=s.replace("==1+extra*(op=='record')","==1+(1+extra)*(op=='record')")
exec(s)
def calls(path):
    return [json.loads(line) for line in (path/'calls.jsonl').read_text().splitlines()]
for lang in ['js','py']:
    os.chdir(home/('new-'+lang))
    legacy=calls(Path(lang+'-schema1-results'))
    unknown=calls(Path(lang+'-schema9-results'))
    result=Path(lang+'-results')
    current=calls(result)
    assert 'FileNotFoundError' in Path('initial.log').read_text()
    assert len(legacy)==4 and legacy[0][3:]==legacy[1][3:] and legacy[2][3:]==legacy[3][3:]
    assert 'fresh --work' in legacy[-1][4] and 'no expected attempt' in legacy[1][4]
    assert len(unknown)==2 and unknown[0][3:]==unknown[1][3:] and 'unknown schema' in unknown[1][4]
    assert 'unknown schema' in current[0][4] and 'no expected attempt' in current[1][4]
    assert len(current)+6<=75 and any('missing refusal' in c[4] for c in current)
    for name in ['fault','second','equivalent','partial','first','final']:
        evidence=read(result/(name+'.evidence'))
        p=evidence['plan']
        assert p['review']['schema']==2 and p['review']['tools']==read(Path('oracle.json'))['tools']
        assert p['oracle']==digest(read(Path('oracle.json')))
        assert p['compiled_pack_grammar_adapter']==(home/'evaluated352').read_text().split()[0]
        if name=='partial':
            assert read(Path('raw')/(evidence['invocation']['run']+'-step')/'config.json')['env']['DROP']=='1'
    assert len(list(Path('raw').glob('*/receipt.json')))==13
    assert len(list(Path('raw').glob('*/*.events')))==37
    print(lang,len(current)+6,'commands including schema controls')
    examine(lang)
os.chdir(home)
rows=read(Path('migration/progress.json'))
def results(i):
    return {(n,l,c,v):(rc,out) for n,l,b,c,v,rc,out in rows if b==i}
assert len(rows)==624 and len(results('new'))==312 and results('old')==results('new')
assert all(rc==3 and 'observation_v1' in msg for rc,msg in results('new').values())
print('312 identical reader pairs. No older research format accepted.')
