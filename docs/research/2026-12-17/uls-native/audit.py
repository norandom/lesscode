from common import *

ledger={}
def check(path,label,expected):
    assert ledger.pop((path,label))==expected,(path,label)
for lang,count in [('js',36),('ts',37),('py',25),('java',19),('rs',15)]:
    rows=list(map(json.loads,(logs/(lang+'.jsonl')).read_text().splitlines()))
    seconds=sum(r[3]-r[2] for r in rows)/1e9
    assert len(rows)==count<=40 and seconds<360 and rows[-1][3]-rows[0][2]<1200e9
    for key,label,t,u,rc,*_ in rows:
        assert 0<u-t<45e9 and (key,label) not in ledger
        ledger[key,label]=rc
    print(lang,len(rows),round(seconds,3),'seconds')
    nodepath=lang in ['js','ts']
    for key in ['base','fault','unseen']+(['rename','reverse'] if nodepath else ['names']):
        group=lang+'/'+key
        d=logs/group
        req,plan=read(d/'request'),read(d/'plan.out')
        assert req.keys()==plan.keys() and all(plan[p]['before']==req[p][2] and plan[p]['pack'] for p in req)
        check(group,'plan',0)
        rc=(100 if lang=='rs' else 1) if key in ['fault','unseen'] else 0
        check(group,'plain',rc)
        if lang=='java': check(group,'build-plain',0)
        if lang in ['java','rs','ts']:
            check(group,'build',0 if key!='names' else 1 if lang=='java' else 101)
        if key=='names':
            if lang=='py': check(group,'observed',1)
            file='observed.out' if lang=='py' else 'build.err'
            assert {'py':"name 'f' is not defined",'java':'variable current','rs':'cannot find value `data`'}[lang] in (d/file).read_text()
            continue
        check(group,'observed',rc)
        if nodepath:
            token=json.loads((d/'events').read_text().splitlines()[0])[0]
            vals=events(d,'events',token,plan)
            assert len(vals)==6 and [v[0] for v in vals]==['test','v4','write','write','error','end']
            val=80 if key=='unseen' else 64
            assert vals[2:4]==[['write',0,128] if key=='reverse' else ['write',val,0],['write',val,128]]
            assert vals[-1][1:]==vals[-2][2:]==([0,0] if key=='fault' else [val,128])
            if key=='base':
                for label in ['stale','ambiguous','omitted','no-node']: check(group,label,127 if label=='no-node' else 3)
                if lang=='js':
                    old=read(root/'previous/records/js/original/receipt')['workers'][0][1]
                    assert {r[4]:[i for i,_ in r[-1]] for r in old if r[3]=='load' and r[-1]}=={
                        p:[i for i,_ in v['edits']] for p,v in plan.items()}
        else:
            vals=read(d/'ordered')
            n={'py':[3,0,1],'java':[5,4,6],'rs':[1,0,2]}[lang][['base','fault','unseen'].index(key)]
            assert int(vals[-1][-1])==n
            if lang=='py':
                assert vals[1][1]=='_make_keys_list' and vals[3][1]==n and vals[-2][1]=='BadSignature'
            else:
                assert int(vals[-2][-1])==n and vals[-1][1]==('IOException' if lang=='java' else 'DataTooLong')
                assert not any(e[0]=='array' for e in vals)
for key in ['base','altered','pair','unseen']:
    g='cross/'+key
    d=logs/g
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
for key,rc in [('first',0),('stale',2),('second',0),('dirty',3)]:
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
    if rc:
        assert verdict['result']=='not_judged'
        continue
    e=read(d/(key+'.evidence.json'))
    assert state['verdict_sha256']==sha(d/(key+'.verdict.json'))
    assert verdict['observation_sha256']==sha(d/(key+'.evidence.json'))
    worker=e['criteria'][0]['observation']['worker']
    assert worker['run']==state['run'] and worker['events']==(logs/'py/base/ordered').read_text()
    assert worker['artifacts']==read(d/state['run']/'plan')
assert len({s['run'] for s in states})==4
for key in ['earlier','incomplete','current','revoked']:
    for cmd in ['record','guard']: check('publication',cmd+'-'+key,int(key!='current'))
check('publication','repeat-current',0)
assert not ledger
subprocess.run(['git','clone','-q','--bare',d/'result.bundle','repo.git'],check=True)
show=lambda p:subprocess.check_output(['git','--git-dir=repo.git','show','current:.kiro/'+p])
for p in ['verdict.json','evidence.json']:
    assert show('specs/trial/'+p)==(d/('second.'+p)).read_bytes()
line,=show('ledger.jsonl').splitlines()
assert json.loads(line)['verdict_sha256']==states[2]['verdict_sha256']
print('five targets, three rename failures, four crossings, six mutations, one committed record')
