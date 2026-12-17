from pathlib import Path
import copy, hashlib, json

read = lambda p: json.loads(p.read_bytes())
digest = lambda data: hashlib.sha256(data).hexdigest()
encoded = lambda r: (json.dumps(r,sort_keys=True)+'\n').encode()


def seal(dst,expected,rc):
    workers = []
    for path in sorted(dst.glob('event.*')):
        events = list(map(json.loads,path.read_text().splitlines()))
        if any(row[3]=='test' for row in events):
            workers.append([int(path.suffix[1:]),events])
    return dict(header=expected,workers=workers,exit=rc)


def judge(expected,built,receipt,selection):
    if selection['status']!='finished' or selection['id']!=expected['id']:
        return 'gap attempt incomplete'
    if receipt['header']!=expected:
        return 'gap substituted attempt'
    if selection['digest']!=digest(encoded(receipt)):
        return 'gap changed receipt'
    if len(receipt['workers'])!=1:
        return 'gap test worker'
    pid,events = receipt['workers'][0]
    if not events or any(r[:3]!=[expected['id'],pid,events[0][2]] for r in events):
        return 'gap worker identity'
    loads = {}
    observed = []
    for row in events:
        event = row[3:]
        if event[0]=='load':
            path,h = event[1:3]
            if built.get(path)!=h:
                return 'gap loaded '+path
            loads[path]=event
        else:
            observed.append(event)
    lang = expected['lang']
    fault = expected['arm']=='fault'
    test = expected['test']
    if test not in loads:
        return 'gap missing '+test
    if lang=='py':
        if not str(events[0][2]).startswith('gw'):
            return 'gap xdist'
        for p in ['serializer','encoding','signer']:
            if 'src/itsdangerous/'+p+'.py' not in loads:
                return 'gap '+p
        pos = 0 if fault else 3
        ordered = [['test',test+'::test_bad_stream_is_consumed'],['want','_make_keys_list',71,"'fixture'"],
                   ['load-call',0],['loads',pos,"b'bad'"],['want','loads',336,"b'bad'"],
                   ['error','BadSignature',pos],['end',pos]]
        observed = [e for e in observed if e[0]!='want' or e[1] in ('_make_keys_list','loads')]
    elif lang in ('ts','js'):
        prefix = 'dist/src/' if lang=='ts' else 'src/'
        for p,n in [('v4.js',4),('rng.js',1)]:
            if len(loads.get(prefix+p,[[]])[-1])!=n:
                return 'gap probe '+p
        state = [0,0] if fault else [64,128]
        ordered = [['test',test],['v4',0,0],['write',64,0],['write',64,128],
                   ['error','RangeError' if lang=='ts' else 'TypeError',*state],['end',*state]]
    else:
        from compiled import oracle
        ordered = oracle(lang,test,fault,loads)
    if observed!=ordered:
        return 'gap call or state '+test
    if receipt['exit']!=(0 if not fault else 100 if lang=='rs' else 1):
        return 'gap regression exit'
    return 'fault' if fault else 'matched'


def challenge(base,replay=False):
    dst = base/'fresh'
    expected,built,rec,sel = (read(dst/k) for k in ('expected','built','receipt','selection'))
    assert judge(expected,built,rec,sel)=='matched'
    older = read(base/'original/receipt')
    assert older['header']['id']!=expected['id']
    results = {}
    def refuse(label,r,s):
        answer = judge(expected,built,r,s)
        assert answer.startswith('gap '),label
        results[label]=answer
    refuse('swap',older,sel)
    refuse('interrupt',rec,dict(id='new',status='started'))
    for attack in ['load','alias','worker','call','relabel']:
        x = copy.deepcopy(rec)
        rows = x['workers'][0][1]
        test = next(e for e in rows if e[3]=='load' and e[4]==expected['test'])
        if attack=='load': test[5]='0'*64
        if attack=='alias': test[4]='alias/'+test[4]
        if attack=='worker': rows[-1][1]+=1
        if attack=='call': rows.pop(next(i for i,e in enumerate(rows) if e[3] not in ('load','test')))
        if attack=='relabel': x['workers']=older['workers']
        refuse(attack,x,dict(sel,digest=digest(encoded(x))))
    if replay:
        assert results==read(base/'refusals')
    else:
        (base/'refusals').write_bytes(encoded(results))
    return results
