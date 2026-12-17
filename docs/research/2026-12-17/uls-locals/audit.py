from common import *
import re
prior=root/'previous/logs'
pins=read(logs/'pins.json')
def token(data,r):
    return data[r['start']:r['end']].decode()
def commands(lang):
    ledger={}
    rows=list(map(json.loads,(logs/(lang+'.jsonl')).read_text().splitlines()))
    seconds=sum(r[3]-r[2] for r in rows)/1e9
    assert len(rows)<=40 and seconds<360 and rows[-1][3]-rows[0][2]<1200e9
    for group,stage,t,u,rc,*_ in rows:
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
        check('plan',3 if nodecase else 0)
        assert not (d/'events').exists() and not (d/'observed.out').exists()
        req=read(d/'request')
        assert all(sha(d/'original'/p)==v[2] for p,v in req.items())
        if nodecase:
            assert 'binding gap' in (d/'plan.err').read_text() and not (d/'plan.out').read_bytes()
        else:
            local,call={'py':('_uls',"_uls('load-call',_uls.tell())"),
                        'java':('Witness','Witness.event("single "+Witness+')}[lang]
            plan=read(d/'plan.out')
            (path,row),=[(p,r) for p,r in plan.items() if r['binding'].get('name')==local]
            b=row['binding']
            data=(d/'original'/path).read_bytes()
            assert token(data,b['declaration'])==local
            assert any(call in code and b['declaration']['end']<pos<b['scope']['end'] for pos,code in row['edits'])
            print(lang,'unsafe plan retained before application',local)
    assert not ledger,ledger
print('22 matched pairs including 5 renames, 30 refusals, 10 passing plain shadow and decoy controls')
print('helper collisions: 2 refusals, 1 preserved Rust observation, 2 unsafe plans')
