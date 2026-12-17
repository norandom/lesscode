from common import *
import re
prior=root/'previous/logs'
pins=read(logs/'pins.json')
extra={}
contract=read(logs/'contracts.json')
seen_roles=set()
def provider(p,row):
    role=row['role']
    seen_roles.add(role)
    name={'encoding':'native_events.py','stream':'native_events.py','stream-test':'native_events.py',
          'bits':'compiled.py','mode':'compiled.py','bits-test':'compiled.py','reader':'compiled.py',
          'reader-test':'compiled.py'}.get(role,'loader.mjs')
    assert row['provider']==dict(file=name,sha256=contract['providers'][name],contract=sha(logs/'contracts.json'))
    rule,=[v for v in contract['templates'][role] if v['path']==p]
    local=row['binding'].get('name','')
    assert sorted(s.replace('@local@',local) for s in rule['edits'])==sorted(code for _,code in row['edits'])
def token(data,r):
    return data[r['start']:r['end']].decode()
def commands(lang):
    ledger={}
    rows=list(map(json.loads,(logs/(lang+'.jsonl')).read_text().splitlines()))
    seconds=sum(r[3]-r[2] for r in rows)/1e9
    assert len(rows)<=64 and seconds<360 and rows[-1][3]-rows[0][2]<1200e9
    for group,stage,t,u,rc,*_ in rows:
        assert 0<u-t<45e9
        if group=='publication' or group.startswith('cross/'):
            assert (group,stage) not in extra
            extra[group,stage]=rc
            continue
        l,k=group.split('/')
        assert l==lang and (k,stage) not in ledger and 0<u-t<45e9
        ledger[k,stage]=rc
    print(lang,len(rows),round(seconds,3),'seconds')
    return ledger
def node_values(d):
    rows=list(map(json.loads,(d/'events').read_text().splitlines()))
    return [r[2:] for r in rows if r[2]!='module']
def state(d):
    if nodecase:
        rows=list(map(json.loads,(d/'events').read_text().splitlines()))
        return events(d,'events',rows[0][0],plan)
    if lang=='py':
        rows=list(map(json.loads,(d/'events').read_text().splitlines()))
        assert {r[4]:r[5] for r in rows if r[3]=='module'}=={p:v['after'] for p,v in plan.items()}
        result=[r[3:] for r in rows if r[3]!='module' and (r[3]!='want' or r[4] in ['_make_keys_list','loads'])]
    else:
        f,=d.glob('event.*')
        rows=list(map(json.loads,f.read_text().splitlines()))
        loads={r[4]:r[5] for r in rows if r[3]=='load'}
        assert loads and all(read(d/'built')[p]==h for p,h in loads.items())
        result=[r[3:] for r in rows if r[3]!='load']
    assert len({tuple(r[:3]) for r in rows})==1 and result==read(d/'ordered')
    return result
for lang in ['js','ts','py','java','rs']:
    ledger=commands(lang)
    nodecase=lang in ['js','ts']
    old,new={'py':('f','input_stream'),'java':('current','unit'),'rs':('data','payload')}.get(lang,('rnds','poolBytes'))
    def check(stage,rc=0):
        assert ledger.pop((key,stage))==rc,(lang,key,stage)
    for key in ['base','fault','unseen']+(['reverse','rename'] if nodecase else ['names'])+(['capture'] if lang=='rs' else []):
        d=logs/lang/key
        req,plan=read(d/'request'),read(d/'plan.out')
        rc=(100 if lang=='rs' else 1) if key in ['fault','unseen'] else 0
        check('plan')
        check('plain',rc)
        check('observed',rc)
        if lang=='java': check('build-plain')
        if lang in ['java','rs','ts']: check('build')
        if nodecase and key=='base':
            for stage in ['stale','ambiguous','omitted','no-node']: check(stage,127 if stage=='no-node' else 3)
        assert req.keys()==plan.keys()
        seen=[]
        for path,row in plan.items():
            provider(path,row)
            data=(d/'original'/path).read_bytes()
            assert digest(data)==row['before']==req[path][2] and row['pack']
            b=row['binding']
            if 'name' in b:
                name='witness' if key=='capture' else new if key in ['rename','names'] else old
                assert name==b['name']==token(data,b['declaration'])
                assert len(b['uses'])==(2 if nodecase or lang=='rs' else 1)
                for use in b['uses']:
                    assert token(data,use)==name
                    assert b['scope']['start']<=b['declaration']['start']<use['start']<b['scope']['end']
                if lang=='py':
                    assert digest(token(data,b['context']['callee']).encode()) in pins['loads']
                seen.append(name)
            else:
                assert row['before'] in pins[row['role']]
            for i,code in row['edits']:
                data=data[:i]+code.encode()+data[i:]
            assert digest(data)==row['after']
        assert len(seen)==1
        ref=prior/lang/('base' if key in ['rename','names','capture'] else key)
        assert state(d)==(node_values(ref) if nodecase else read(ref/'ordered'))
    for key in ['shadow','decoy','missing','wrong','aux','stale']:
        d=logs/lang/key
        req=read(d/'request')
        if key in ['shadow','decoy']:
            if lang in ['ts','java']: check('build-plain')
            check('plain')
        check('refuse',3)
        diff=[p for p,v in req.items() if sha(d/'original'/p)!=v[2]]
        err=(d/'refuse.err').read_text()
        assert not (d/'refuse.out').read_bytes() and not (d/'events').exists()
        if key=='stale': assert len(diff)==1 and diff[0] in err and 'stale' in err
        else: assert not diff and re.search(r':\d+: binding gap',err),err
    if lang!='rs':
        key='capture'
        d=logs/lang/key
        if lang in ['java','ts']: check('build-plain')
        check('plain')
        check('plan',3)
        assert not (d/'events').exists() and not (d/'observed.out').exists()
        req=read(d/'request')
        assert all(sha(d/'original'/p)==v[2] for p,v in req.items())

        assert 'binding gap' in (d/'plan.err').read_text() and not (d/'plan.out').read_bytes()
    for key,reason in [('scope','binding gap'),('partial','missing or competing observer role'),
                       ('absent','missing provider'),('substitute','changed provider')]:
        d=logs/lang/key
        check('refuse',3)
        assert not (d/'refuse.out').read_bytes() and reason in (d/'refuse.err').read_text()
        if key=='absent': assert not (d/'helper').exists()
        if key=='substitute': assert read(d/'helper') not in contract['providers'].values()
        if key=='scope': assert sha(d/'changed') in [v[2] for v in read(d/'request').values()]
    assert not ledger,ledger
print('22 matched pairs, 30 withheld plans, 4 helper refusals, one qualified Rust call, 20 further refusals')
ledger=extra
def check(g,stage,rc):
    assert ledger.pop((g,stage))==rc,(g,stage)
for key in ['base','altered','pair','unseen']:
    g='cross/'+key
    d=logs/g
    for p,row in read(d/'plan.out').items():
        provider(p,row)
        data=(d/'original'/p).read_bytes()
        assert digest(data)==row['before']
        for pos,expr in row['edits']: data=data[:pos]+expr.encode()+data[pos:]
        assert digest(data)==row['after']
    for cmd in ['suite','direct','build','plan']: check(g,cmd,0)
    if key=='base':
        check(g,'missing',1)
        check(g,'incomplete',3)
    for i in range(2 if key in ('base','altered') else 1):
        for cmd in ['plain','observed']: check(g,cmd+str(i),i)
        path=d/str(i)
        rows=events(d,str(i),json.loads(path.read_text().splitlines()[0])[0],read(d/'plan.out'))
        hand=[e for e in rows if e[0]!='start']
        mark={'base':'','altered':'!','pair':'!','unseen':'~'}[key]
        assert hand[0][1][1]==mark+'example.com' and hand[1][1]==('' if key=='pair' else mark)+'example.com'
        assert (d/f'plain{i}.out').read_bytes()==(d/f'observed{i}.out').read_bytes()
assert (logs/'cross/base/plain0.out').read_bytes()==(logs/'cross/pair/plain0.out').read_bytes()
d=logs/'publication'
states=[]
for key,rc in [('first',0),('stale',2),('substitution',2),('second',0),('dirty',3)]:
    check('publication',key,rc)
    state=read(d/(key+'.selection'))
    states.append(state)
    if key=='dirty':
        assert state['status']=='incomplete'
        continue
    for side in ['step','base']:
        assert read(d/key/(side+'-run.json'))['counts_by_class']=={'killed':1}
    verdict=read(d/(key+'.verdict.json'))
    assert verdict['run']==state['run'] and verdict['revision']==states[0]['candidate']
    if key=='substitution':
        worker=read(d/state['run']/'report')['worker']
        assert worker['run']==state['run'] and worker['events']==(logs/'py/base/ordered').read_text()
        assert worker['artifacts']['src/itsdangerous/serializer.py']['provider']['sha256']=='0'*64
        assert read(d/state['run']/'plan')['src/itsdangerous/serializer.py']['provider']['sha256']==contract['providers']['native_events.py']
    if rc:
        assert verdict['result']=='not_judged'
        continue
    e=read(d/(key+'.evidence.json'))
    assert state['verdict_sha256']==sha(d/(key+'.verdict.json'))
    assert verdict['observation_sha256']==sha(d/(key+'.evidence.json'))
    worker=e['criteria'][0]['observation']['worker']
    assert worker['run']==state['run'] and worker['events']==(logs/'py/base/ordered').read_text()
    assert worker['adapter']==contract['providers']['criterion.py']
    for p,row in worker['artifacts'].items(): provider(p,row)
    assert worker['artifacts']==read(d/state['run']/'plan')
assert len({s['run'] for s in states})==5
for key in ['earlier','incomplete','substituted','current','revoked']:
    for cmd in ['record','guard']: check('publication',cmd+'-'+key,int(key!='current'))
check('publication','repeat-current',0)
assert not ledger
subprocess.run(['git','clone','-q','--bare',d/'result.bundle','repo.git'],check=True)
show=lambda p:subprocess.check_output(['git','--git-dir=repo.git','show','current:.kiro/'+p])
for p in ['verdict.json','evidence.json']:
    assert show('specs/trial/'+p)==(d/('second.'+p)).read_bytes()
line,=show('ledger.jsonl').splitlines()
assert json.loads(line)['verdict_sha256']==states[3]['verdict_sha256']
assert seen_roles==set(contract['templates']) and len(seen_roles)==13
print('13 roles, four crossings, eight mutation receipts, one committed record')
