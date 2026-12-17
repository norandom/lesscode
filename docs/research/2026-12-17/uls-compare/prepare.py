import copy, hashlib, json, random
from pathlib import Path

read = lambda p:json.loads(p.read_bytes())
sha = lambda b:hashlib.sha256(b).hexdigest()
pairs = []
for lang in ['py','ts','js','java','rs']:
    base = Path('records')/lang
    log = list(map(json.loads,(base/'commands').read_text().splitlines()))
    def project(key):
        d = base/key
        s,r,x,b = (read(d/f) for f in ('selection','receipt','expected','built'))
        assert s['digest']==sha((d/'receipt').read_bytes()) and s['status']=='finished'
        assert r['header']==x and x['id']==s['id']
        assert x['build']==sha((d/'built').read_bytes()) and x['inputs']==sha((d/'inputs').read_bytes())
        call, = [c for c in log if c[:2]==[key,'regression']]
        assert sha(call[6][2].encode())==x['command'] and call[7]['ATTEMPT']==x['id']
        tests = {p:h for p,h in read(d/'inputs').items() if p.endswith(
            ('test_cursor.py','failure.test.js','failure.test.ts','PositionTest.java','indicator.rs'))}
        assert len(tests)==1
        contract = sha(json.dumps([x['lang'],tests,x['tools'],x['observer']],sort_keys=True).encode())
        return [s['id'],x['test'],b,r['workers'],contract]
    ref = project('original')
    def send(key,candidate,outcome):
        pairs.append(([ref,candidate],[lang,key,outcome]))
    for key in ['fresh','fault','alias','emit']:
        if (base/key).exists():
            send(key,project(key),{'fresh':'same','fault':'different'}.get(key,'open'))
    for action in ['missing','mixed','no-test','swap','ending','contract','value','partial','type','order']:
        c = project('fault' if action=='partial' else 'fresh')
        rows = c[3][0][1]
        ids = [i for i,e in enumerate(rows) if e[3]!='load']
        if action=='missing' or action=='partial': rows.pop(ids[1])
        if action=='mixed': rows[-1][1]+=1
        if action=='no-test': rows.remove(next(r for r in rows if r[3:5]==['load',c[1]]))
        if action=='swap': c[3]=ref[3]
        if action=='ending': rows.pop(ids[-1])
        if action=='contract': c[-1]='other'
        if action=='value': rows[ids[1]][-1]='altered'
        if action=='type':
            if lang not in ('ts','js'): continue
            assert rows[ids[1]][-1]==0
            rows[ids[1]][-1]=False
        if action=='order':
            if lang not in ('ts','js'): continue
            i,j = [idx for idx in ids if rows[idx][3]=='write']
            rows[i],rows[j]=rows[j],rows[i]
        send(action,c,'different' if action in ('value','order','type') else 'open')
random.Random(244).shuffle(pairs)
for i,path in enumerate(['in','oracle']):
    Path(path).write_text(''.join(json.dumps(pair[i],sort_keys=True)+'\n' for pair in pairs))
