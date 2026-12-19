"""Condense the ten independently checked histories into one result."""
from pathlib import Path
import json, hashlib, sys
assert __debug__
def sha(data):
    return hashlib.sha256(data).hexdigest()
core=sha(Path(sys.argv[1]).read_bytes())
rows={}
for key in 'base caller callee both restored missing stale0 stale1 stale2 stale3'.split():
    repo,=[p/key/'repo' for p in map(Path,sys.argv[2:]) if (p/key/'repo').exists()]
    evidence=(repo/'.kiro/specs/import/evidence.json').read_bytes()
    doc=json.loads(evidence)
    assert doc['plan']['engine']==core
    verdict=json.loads((repo/'.kiro/specs/import/verdict.json').read_bytes())
    boundary=doc['boundary']
    assert verdict['comparison']['manifest_sha256']==sha(evidence)
    row=dict(run=doc['run'],digest=sha(evidence),result=verdict['result'],components={},events={})
    for side in ['base','step']:
        arm=boundary[side]
        assert arm['caller']['exit']==arm['callee']['exit']==0 and 'pass 19' in arm['callee']['output']
        row['components'][side]=[0,19]
        events=[case['events'][3:] for case in arm.get('cases',[])]
        row['events'][side]=events
    assert len(row['events']['base'])==4
    if key in ['base','callee','restored']:
        assert row['result']=='accepted' and doc['invocation']['status']=='complete'
        assert (repo.parent/'guard.log').read_text().strip()=='main: accepted'
        assert row['events']['base']==row['events']['step']
    else:
        assert doc['invocation']['status']=='partial'
        assert not (repo/'.kiro/steps/ledger.jsonl').exists()
        if key in ['caller','both']:
            assert row['result']=='refused'
            row['differences']=boundary['differences']
            assert row['differences']==[[i,1] for i in range(4)]
        else:
            assert row['result']=='not_judged' and not row['events']['step']
            row['gap']=boundary['step']['gap']
    rows[key]=row
assert len(set(r['run'] for r in rows.values()))==10
print(json.dumps(dict(engine=core,arms=rows),ensure_ascii=False,indent=2))
