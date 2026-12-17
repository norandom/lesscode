from pathlib import Path
import json, uuid, datetime

root = Path('records')
rows = list(map(json.loads,(root/'calls').read_text().splitlines()))
events = {(k,n):rc for k,n,t,u,rc,args,env in rows}
assert len(rows) == len(events) == 94
assert all(0 < u-t < 30e9 for k,n,t,u,*_ in rows)
elapsed = sum(u-t for k,n,t,u,*_ in rows)
assert elapsed < 300e9
print('seconds', elapsed/1e9, 'wall', (rows[-1][3]-rows[0][2])/1e9)
print(datetime.datetime.fromtimestamp(rows[0][2]/1e9,datetime.timezone.utc))
for k,n,t,u,rc,args,env in rows:
    if 'deconvolute' in args or n == 'no-node':
        assert env['PATH'] == '/absent'
handler, binfile = 'dist/esm/uuid-bin.js', 'dist/esm/bin/uuid'
snapshots, hashes = {}, {}


def checked(label, rc=0):
    assert events.pop((key,label)) == rc
    return (out/(label+'.out')).read_text()


def verify(inv, analysis, manifest):
    data = json.loads(checked(inv))
    tree = data['inventory']
    assert tree['complete'] is False and tree['review_required']
    files = tree['files']
    assert {p:f['sha256'] for p,f in files.items()} == manifest
    assert files[binfile]['role'] == 'generated'
    assert files['src/uuid-bin.ts']['role'] == 'source'
    gap = json.loads(checked(analysis,1))['blocked'][0]['gaps'][0]
    assert gap['reason'] == 'unverified module crossing'
    target = gap['bins'][0]['target']
    assert target == ('missing' if key == 'missing' else dict(file=handler,sha256=manifest[handler]))
    return data['snapshot']


for key in ['base','caller','callee','both','restored','missing']:
    out = root/key
    files = json.loads((out/'manifest').read_text())
    hashes[key] = files
    snapshots[key] = verify('inventory','analysis',files)
    assert files['src/bin/uuid'] == files[binfile]
    assert 'pass 19' in checked('suite')
    checked('syntax')
    if key == 'missing':
        checked('absent',1)
        assert 'ERR_MODULE_NOT_FOUND' in (out/'absent.err').read_text()
        assert files == {k:v for k,v in hashes['base'].items() if k != handler}
        continue
    checked('build')
    prefix = '!' if key in ['caller','both'] else ''
    for i,(name,ns) in enumerate([('example.com','DNS'),('café','URL'),(' example.com ','DNS'),('example.com',' DNS ')]):
        received = prefix+name
        actual = received.removeprefix('!') if key in ['callee','both'] else received
        space = {'DNS':uuid.NAMESPACE_DNS, 'URL':uuid.NAMESPACE_URL}.get(ns)
        code = int(space is None)
        def result(s):
            return str(uuid.uuid5(space,s))+'\n' if space else ''
        for kind in ['direct','plain','trace']:
            label = kind+str(i)
            assert checked(label,code) == result(name if kind=='direct' else actual)
            if code:
                assert 'TypeError: Invalid UUID' in (out/(label+'.err')).read_text()
        trace = list(map(json.loads,(out/f'{i}.events').read_text().splitlines()))
        assert trace == [['start',['v5',name,ns]],['load',files[handler]],
                         ['receive',['v5',received,ns]],['call',actual,str(space or ns),[]],
                         ['throw','TypeError','Invalid UUID'] if code else ['stdout',result(actual)],
                         ['exit',code]]
    print(key,len(files),snapshots[key],files[handler])
    if key == 'restored':
        checked('no-node',127)
        assert 'node' in (out/'no-node.err').read_text()
        checked('stale',3)
        assert 'stale JavaScript review' in (out/'stale.err').read_text()
        mixed = dict(files)
        mixed[handler] = hashes['both'][handler]
        assert verify('updated','fresh',mixed) not in snapshots.values()
assert snapshots['base'] == snapshots['restored']
assert len(set(snapshots.values())) == 5 and not events
