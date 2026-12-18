from pathlib import Path
import json
import os
import sys

assert __debug__
w = Path(os.environ['W'])
if sys.argv[1]=='stage':
    source = (Path(__file__).parent.parent/'uls-readers/matrix.py').read_text()
    # Keep the actual commands and ledger and checkout invariants.
    # Evaluate each production result against both baselines after collection.
    code = source[:source.index('                assert result.returncode==expected')]
    code += "        assert not git(repo,'status','--porcelain')\nassert len(records)==624\n"
    (w/'kit/matrix.py').write_text(code)
    sys.exit()

def extract(file, reader):
    rows = json.loads((w/file).read_bytes())
    data = {(n,l,c,v):(rc,out) for n,l,i,c,v,rc,out in rows if i==reader}
    assert len(data)==312
    return data

before = extract('progress.json','old')
after = extract('progress.json','new')
reference = extract('research.json','new')
assert before.keys()==after.keys()==reference.keys()
assert all(rc==int(k[2]!='restored') for k,(rc,_) in reference.items())
summary={}
for name, other in [('pre_A',before),('R341',reference)]:
    changes=[k for k in after if after[k]!=other[k]]
    exits=[k for k in after if after[k][0]!=other[k][0]]
    first=(exits or changes or [None])[0]
    summary[name]=dict(cases=len(after),accepts=sum(not v[0] for v in after.values()),
        baseline_accepts=sum(not v[0] for v in other.values()),exit_changes=len(exits),
        all_changes=len(changes),first=[first,other[first],after[first]] if first else None,
        newly_accepted=sum(after[k][0]==0 for k in exits),newly_refused=sum(other[k][0]==0 for k in exits))
(w/'decisions.json').write_text(json.dumps(summary,indent=2))
print(summary)
