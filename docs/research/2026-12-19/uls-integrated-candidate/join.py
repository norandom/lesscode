"""Independent, ordered invocation comparison. Run with assertions enabled."""
from review import policy,verify,records,root,identities
import json,os
assert __debug__
pin=os.environ.pop('LESSCODE_REVIEW_REVISION')
for supplied in [None,'1'*40]:
    if supplied:os.environ['LESSCODE_REVIEW_REVISION']=supplied
    try:policy()
    except ValueError as e:assert str(e)=='review revision'
    else:raise AssertionError('unreviewed')
os.environ['LESSCODE_REVIEW_REVISION']=pin
p=policy()
assert p['tools']==identities()
handler='dist/esm/uuid-bin.js'
launcher='dist/esm/bin/uuid'
def get(k,f):
    return json.loads((records/k/f).read_bytes())
def decision(k,which='inventory'):
    manifest=p['arms'][k]
    inv=get(k,which)
    files=inv['files']
    if manifest!={f:v['sha256'] for f,v in files.items()}:return 'stale endpoint'
    edge,=files[launcher]['modules']['dependencies']
    assert edge['request']=='../uuid-bin.js' and manifest[launcher]==manifest['src/bin/uuid']
    if not edge['target'] and handler not in manifest:return 'missing endpoint'
    assert edge['target']==handler
    def read(key,i):
        lines=(records/key/f'{i}.events').read_text().splitlines()
        events=list(map(json.loads,lines))
        assert events[1]==['load',p['arms'][key][handler]]
        assert events[2][0]=='receive' and events[-1][0]=='exit'
        return events[:1]+events[2:]
    return [next((n for n,(x,y) in enumerate(zip(read('base',i),read(k,i),strict=True)) if x!=y),None) for i in range(4)]
out={}
for k in p['arms']:
    try:verify(k,root/'arms'/k)
    except ValueError as e:assert k=='restored' and str(e)=='stale endpoint'
    else:assert k!='restored'
    d=decision(k)
    if k=='missing':assert d=='missing endpoint'
    elif k in ('caller','both'):assert d==[1]*4
    else:assert d==[None]*4
    out[k]=dict(snapshot=get(k,'inventory')['snapshot'],first=d,syntax=0,suite=19)
assert decision('restored','updated')=='stale endpoint'
assert decision('caller','inventory')!=decision('base')
assert get('base','manifest')[handler]!=get('both','manifest')[handler]
print(json.dumps(dict(pin=pin,arms=out,stale='withheld',unreviewed='withheld'),sort_keys=True))
