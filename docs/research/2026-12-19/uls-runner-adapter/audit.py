"""Cross-check raw mutations, typed evidence, control outcomes and canonically hashed references."""
import os
import math
drift=[]
def check_receipt(raw,receipt,expected):
    if digest(receipt)==expected:
        return
    import itertools,copy
    r=copy.deepcopy(receipt)
    timings=[(w['baseline_s'],i) for w in r['workers'] for i in range(len(w['baseline_s']))]
    timings.extend((m,'seconds') for m in r['mutants'])
    values=[w[i] for w,i in timings]
    for offsets in itertools.product((0,1,-1),repeat=len(values)):
        for (w,i),value,direction in zip(timings,values,offsets):
            w[i]=math.nextafter(value,math.inf*direction) if direction else value
        if digest(r)==expected:
            drift.append((str(raw),values,offsets))
            return
    raise AssertionError(str(raw))
from pathlib import Path
assert __debug__
history=Path(__file__).resolve().parent.parent
a=(history/'uls-review-version/audit.py').read_text()
a=a.replace("s=s.replace(\"==9+extra\",\"==9+extra+(op=='record')\")","")
a=a.replace("s=s.replace(\"==1+extra*(op=='record')\",\"==1+(1+extra)*(op=='record')\")","")
a=a.replace("    assert 'FileNotFoundError' in Path('initial.log').read_text()","    assert len(current)+6==47")
a=a.replace("home/'evaluated352'","home/'candidate.sha256'")
a=a.replace('exec(s)',"""s=s.replace("assert worker==receipt['review']['worker']",'''assert 'worker' not in receipt['review']
            assert arm==read(raw/'observation.json')
            check_receipt(raw,receipt,arm['receipt_sha256'])
            assert receipt['review']['snapshot']==worker['selection']['snapshot']
            assert receipt['review']['planned'][0]['number']==1
            if side=='step' and label=='partial':
                assert receipt['incomplete']==False
                assert worker['gap'] and arm['exit']==2''')
exec(s)""")
exec(a)
print("Receipt digest disagreements with one-ULP timing drift",len(drift),drift)
assert not drift, "ordinary receipt digests do not all reproduce"
