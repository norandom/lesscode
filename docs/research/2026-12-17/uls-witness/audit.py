from judge import *
from pathlib import Path
import datetime

ids = set()
total = 0
for lang,counts,ok,failure in [
        ('py','41 passed','1 passed','AssertionError'),
        ('ts','pass 10','pass 1','ERR_ASSERTION'),
        ('js','pass 5','pass 1','ERR_ASSERTION'),
        ('java','33 tests successful','1 tests successful','expected: <5> but was: <4>'),
        ('rs','49 passed','1 test run: 1 passed','assertion `left == right` failed')]:
    base = Path('records')/lang
    calls = list(map(json.loads,(base/'commands').read_text().splitlines()))
    seconds = sum((u-t)/1e9 for k,stage,t,u,*_ in calls)
    total += len(calls)
    assert len(calls)<=40 and seconds<360 and calls[-1][3]-calls[0][2]<1200e9
    cases = ['plain','plain-fault','original','fault','fresh']
    if lang in ('ts','js'): cases.append('alias')
    if lang=='ts': cases.append('emit')
    keys = set()
    times = {}
    for key,stage,t,u,rc,cwd,cmd,env in calls:
        assert 0<u-t<45e9 and key in cases
        if lang=='rs' and stage=='build' and rc==2:
            assert '--no-run' in (base/'setup/build.err').read_text()
            continue
        assert (key,stage) not in keys
        keys.add((key,stage))
        if stage!='regression':
            assert not rc
            continue
        folder = base/key
        expected = read(folder/'expected')
        assert expected['command']==digest(cmd[2].encode())
        assert env['ATTEMPT']==expected['id'] and expected['id'] not in ids
        ids.add(expected['id'])
        assert rc==read(folder/'exit')
        times[key]=(u-t)/1e9
    def output(d,stage):
        return ''.join((d/(stage+'.'+s)).read_text() for s in ('out','err'))
    for key in cases:
        d = base/key
        x = read(d/'expected')
        fail = 'fault' in key
        assert x['lang']==lang and x['arm']==('fault' if fail else 'base')
        assert x['inputs']==digest((d/'inputs').read_bytes()) and x['build']==digest((d/'built').read_bytes())
        assert x['tools']==read(Path('/kit/identity.json'))
        hook = {'py':'watch.py','ts':'watch.mjs','js':'watch.mjs','java':'initial.py','rs':'compiled.py'}[lang]
        assert x['observer']==digest((Path('/kit')/hook).read_bytes())
        built = read(d/'built')
        assert x['test'] in built and key in times
        assert read(d/'exit')==((100 if lang=='rs' else 1) if fail else 0)
        code = failure if fail else ok
        assert code in output(d,'regression')
        assert code in output(Path('prior/records')/lang/x['arm'],'regression')
        if key.startswith('plain'):
            assert counts in output(d,'suite')
            continue
        plain = base/('plain-fault' if fail else 'plain')
        if lang=='py' and key=='fresh':
            assert (d/'candidate').read_text()==read(Path('r321/fresh.selection'))['candidate']
            assert read(plain/'inputs').items() <= read(d/'inputs').items()
        else:
            assert x['inputs']==read(plain/'expected')['inputs']
        r = read(d/'receipt')
        assert r==seal(d,x,read(d/'exit'))
        answer = judge(x,built,r,read(d/'selection'))
        assert answer==read(d/'decision')
        events = r['workers'][0][1]
        if key=='alias':
            alias, = [e for e in events if e[3]=='load' and e[4].endswith('/other.test.js')]
            assert alias[5]==built[x['test']] and answer=='gap loaded '+alias[4]
        elif key=='emit':
            assert answer=='gap loaded dist/src/v4.js'
        else:
            assert answer==('fault' if fail else 'matched')
        if lang=='py':
            assert len(list(d.glob('event.*')))==2
        if lang in ('ts','js'):
            assert not any(e[3]=='rng' for e in events)
            assert all(e[5]!=e[6] for e in events if e[3]=='load' and e[-1])
        if lang in ('java','rs'):
            raw = (d/'raw').read_text().splitlines()
            assert [line.split()[3:] for line in raw if ' load ' not in line and ' exe ' not in line]==[
                row[3:] for row in events if row[3]!='load']
    assert len(challenge(base,True))==7
    selected = read(base/'selected')
    assert selected==read(base/cases[-1]/'selection')
    for key in ['original','fresh']:
        d = base/key
        status = judge(read(d/'expected'),read(d/'built'),read(d/'receipt'),selected)
        assert status==('matched' if key==cases[-1] else 'gap attempt incomplete')
    d = base/'fresh'
    x,built,r,sel = (read(d/f) for f in ('expected','built','receipt','selection'))
    assert judge(x,built,read(base/'fault/receipt'),sel)=='gap substituted attempt'
    missing = dict(r,workers=[])
    assert judge(x,built,missing,dict(sel,digest=digest(encoded(missing))))=='gap test worker'
    # Recover the runner-written incomplete attempt from the failed build.
    if lang=='rs':
        interrupted = read(base/'setup/selected')
        assert interrupted['status']=='started' and judge(x,built,r,interrupted)=='gap attempt incomplete'
    stamp = datetime.datetime.fromtimestamp(calls[0][2]/1e9,datetime.timezone.utc)
    print(lang, stamp, len(calls), round(seconds,3),
          *(round(times[k],3) for k in ('plain','original','plain-fault','fault')))
print(total,'commands',len(ids),'distinct regression attempts')
