"""Audit captured decisions and prior review coverage without replaying workers."""
from pathlib import Path
import sys, json, hashlib, tarfile
assert __debug__
e=Path(sys.argv[1])
prior=Path(sys.argv[2])
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
originals=read(Path('.kiro/specs/unified-language-support/verification/migration/projects.json'))
summary={}
for k,lang in [('py','python'),('js','javascript'),('java','java'),('rs','rust'),('ts','typescript')]:
    folder=e/k
    d=read(folder/'result.json')
    inv=read(folder/'inventory.out')
    assert inv['snapshot']==d['snapshot']==originals[lang]['snapshot']
    files=inv['files']
    assert len(files)==d['files']==originals[lang]['files']
    row=summary[k]=dict(snapshot=d['snapshot'],files=d['files'],status=d.get('stop',d.get('static')))
    for name,item in files.items():
        assert sha((e.parent/'projects/sources'/k/name).read_bytes())==item['sha256']
    if 'inputs' not in d:continue
    for name,h in {**d['inputs'],**d['config']}.items():assert files[name]['sha256']==h
    paths=d['scope']['sources']
    row.update(sources=paths,tests=d['scope']['tests'],declaration=d['scope']['declaration'])
    assert sorted(d['inputs'])==sorted(paths+d['scope']['tests'])
    assert d['scope']['provider']==originals[lang]['source']
    assert d['route']['op']==originals[lang]['function']
    if 'digest' not in d:continue
    assert sha(json.dumps([d['snapshot'],lang,sorted(paths)],separators=(',',':')).encode())==d['digest']
    assert len(set(d['ambiguous']['alternatives']))==2 and 'gap' in d['ambiguous']
    assert d['stale'][0]==3 and 'stale inventory' in d['stale'][1]
    if 'static' not in d:continue
    assert d['omission'][0]!=0
    assert sorted(read(folder/'measure.out')['files'])==paths
    assert read(folder/'plan-input.json')['files']==paths
    rows=(folder/'plan-input.out').read_text().splitlines()
    assert rows==['source\t'+x for x in paths]+['test\t'+x for x in row['tests']]
    if k not in ('py','js'):continue
    with tarfile.open(prior) as z:
        base='final/originals/'+k+'/'
        def old(name):return json.load(z.extractfile(base+name))
        declaration=old('.kiro/specs/fixture/step.json')
        doc=old('evidence')
        assert doc['invocation']['status']=='complete' and not doc['open']
        declared=declaration['scope']
        assert doc['plan']['step_source']==d['inputs'][d['scope']['provider']]
        row.update(earlier_scope=declared,earlier_sources=doc['plan']['review']['sources'],
            earlier_test_matches=doc['plan']['test']==d['inputs'][d['route']['test']],
            earlier_scope_matches=sorted(declared)==paths)
print(json.dumps(summary,indent=2,sort_keys=True))
