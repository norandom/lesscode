"""Verify the checked scope, selected attempts, exact ledger and links offline."""
import json, hashlib, subprocess, sys
from pathlib import Path
def read(path):
    return json.loads(path.read_bytes())
def sha(data):
    return hashlib.sha256(data).hexdigest()
def digest(value):
    return sha(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())
def verify(core,folder,repo,original):
    name=repo.name if original else repo.parent.name
    work=folder/(name+'-repair') if original else folder/name/'repair'
    evidence,verdict,ledger=('evidence','verdict','ledger') if original else (
        '.kiro/specs/meter/evidence.json','.kiro/specs/meter/verdict.json','.kiro/steps/ledger.jsonl')
    doc=read(repo/evidence)
    assert doc['invocation']['status']=='complete' and not doc['open']
    plan=doc['plan']
    assert plan['engine']==sha(core.read_bytes())
    assert digest(plan)==doc['plan_sha256']
    assert read(repo/verdict)['comparison']['manifest_sha256']==sha((repo/evidence).read_bytes())
    lines=(repo/ledger).read_bytes().splitlines()
    assert len(lines)==1 and json.loads(lines[0])['run']==doc['run']
    report=dict(run=doc['run'],engine=plan['engine'],revision=plan['candidate'],plan_sha256=doc['plan_sha256'],
              evidence=digest(doc),ledger=sha(lines[0]),controls=len(doc['controls']),arms={})
    for side in ['base','step']:
        row=doc['observations'][side]
        assert sha(row['artifact'].encode())==row['receipt_sha256']
        receipt=json.loads(row['artifact'])
        root=work/'attempts'/doc['run']/('observe-'+side)/'src'
        source=plan['contract']['source']
        method=plan['contract']['provider']
        args=[str(core),'deconvolute','discover','--reviewed','--root',str(root),'--lang',plan['language'],'--file',source,'--function',method]
        d=json.loads(subprocess.check_output(args))
        assert not d['truncated'] and d['snapshot']==row['snapshot']
        assert d['scope_sha256']==receipt['review']['scope_sha256'] and d['source_files']==receipt['review']['source_files']
        assert d['pack_sha256']==plan['pack']
        links=doc['invocation']['sides'][side]['calls']
        assert len(links)==3
        for link in links:
            for field in ('test','loaded','effects'):
                ref=link[field]
                data=doc
                for bit in ref['pointer'].split('/')[1:]:
                    data=data[int(bit)] if isinstance(data,list) else data[bit]
                assert digest(data)==ref['sha256']
        report['arms'][side]=dict(snapshot=d['snapshot'],scope=d['scope_sha256'],sources=d['source_files'],links=9)
    return report
if __name__=='__main__':
    core,folder,name=map(Path,sys.argv[1:])
    original=str(name) in ('py','js')
    repo=folder/name if original else folder/name/'repo'
    print(json.dumps(verify(core,folder,repo,original),sort_keys=True))
