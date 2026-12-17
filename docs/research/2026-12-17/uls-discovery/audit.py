from pathlib import Path
import json

root = Path('records')
rows = list(map(json.loads, (root/'calls').read_text().splitlines()))
events = {(ext,label):rc for ext,label,t,u,rc,cmd in rows}
assert len(rows) == len(events) == 30
assert all(0<u-t<20e9 for _,_,t,u,*_ in rows)
elapsed = sum(u-t for _,_,t,u,*_ in rows)
assert elapsed < 120e9
print('calls',len(rows),'seconds',elapsed/1e9)
for lang, test, method, starts in [
    ('py','test_cursor.py','.load',[6,11]), ('ts','failure.test.ts','v4',[9,6]),
    ('js','failure.test.js','v4',[9,6]), ('java','PositionTest.java','nextToken',[142,154]),
    ('rs','indicator.rs','push_alphanumeric_data',[10,217])]:
    out = root/lang
    raw = (out/'first.out').read_bytes()
    for label in ('first','again','restored'):
        assert events.pop((lang,label)) == 0 and (out/(label+'.out')).read_bytes() == raw
    for label, message in [('broken', test+':1:0'), ('overflow','exceeds 256'), ('stale','stale input')]:
        assert events.pop((lang,label)) == 3 and message in (out/(label+'.err')).read_text()
        assert not (out/(label+'.out')).read_bytes()
    data = json.loads(raw)
    assert data['complete'] is False and data['gaps'] and data['status']=='ambiguous'
    assert [span[0] for _,span in data['candidates']] == starts
    files = data['inventory']['files']
    assert {p:h for p,(_,h) in files.items()} == json.loads((out/'manifest').read_text())
    assert [role for p,(role,h) in files.items() if p.endswith(test)] == ['test']
    hits = [span for p,span,kind,_,name in data['sites'] if kind=='call' and p.endswith(test)
            and name and name.endswith(method)]
    assert bool(hits) == (lang!='rs')
    print(lang,len(files),len(data['sites']),data['candidates'],'test leads',hits)
assert not events
