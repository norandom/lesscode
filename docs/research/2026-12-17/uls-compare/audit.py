import json
from pathlib import Path
from collections import Counter

def rows(path):
    return list(map(json.loads,Path(path).read_text().splitlines()))

cases = rows('oracle')
assert len(cases)==len({(l,k) for l,k,o in cases})==57
counts = Counter()
for (lang,key,expected),result in zip(cases,rows('out'),strict=True):
    assert result[0]==expected,(lang,key,result,expected)
    counts[result[0]]+=1
    if key in ['fresh','fault','alias','emit']:
        old = json.loads((Path('records')/lang/key/'decision').read_text())
        assert old.split()[0]==dict(same='matched',different='fault',open='gap')[expected]
        if key=='fault':
            assert result[2][0]==dict(py='loads',ts='error',js='error',java='single',rs='overflow')[lang]
        print(lang,key,*result)
print(len(cases),sorted(counts.items()))
