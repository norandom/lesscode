"""Assemble trusted test adapter fixtures from verified invocation logs, never publication inputs."""
import hashlib
import json
from pathlib import Path
import os
from fixtures import project

def sha(data):
    return hashlib.sha256(data).hexdigest()

def read(p):
    return json.loads(p.read_bytes())

def convert(language,arm):
    key=language+'-'+arm
    files,test,paths,index=project(language,arm)
    target=paths[index]
    d=Path(os.environ['v'])/'evidence'/key
    discovery=read(d/'discovery.out')
    artifacts=read(d/'artifacts.json')
    for p,s in files.items():
        assert artifacts['src/'+p]==sha(s.encode())
    b,=[b for b in discovery['bindings'] if b['static_target']]
    assert b['static_target'][0]==target and b['use'][0]==test
    test_result=read(d/'test.json')
    assert test_result['status']==0 and test_result['start']>=read(d/'discovery.json')['end']
    def site(path,line,column=0):
        return dict(path='src/'+path,line=line,column=column)
    alternatives=[]
    for p in b['alternatives']:
        path,i=p['definition']
        f=discovery['leads'][path]['functions'][i]
        alternatives.append(site(path,f['start_line'],f['start_column']))
    definition=next(x for x in alternatives if x['path']=='src/'+target)
    locations={}
    for name in ['input','before','tags','load','guard','write','error','read','exit']:
        file=target if name in ['load','guard','write'] else test
        for line,s in enumerate(files[file].splitlines(),1):
            if "'"+name+" " in s or '"'+name+' ' in s or '"'+name+'"' in s:
                locations[name]=site(file,line)
                break
    commands={}
    for label in ('build','check','test'):
        if (d/(label+'.json')).exists():
            invocation=read(d/(label+'.json'))
            assert invocation['image']==test_result['image'] and invocation['status']==0
            commands[label]=invocation['command']
    tools={'image':test_result['image'].split(':')[1],
           'commands':sha(json.dumps(commands,sort_keys=True).encode())}
    if language=='typescript':
        tools['typescript']=next(s.split()[0] for s in (d.parent/'setup.sha256').read_text().splitlines() if s.endswith('typescript.tgz'))
    if language=='python':
        tools['install']=sha((d.parent/'install.log').read_bytes())
    inputs=dict(snapshot=discovery['snapshot'],artifacts=artifacts,tools=tools,command=commands['test'])
    attempt=sha((d/'test.json').read_bytes())
    events=(d/'events').read_text()
    rows=events.splitlines()
    # execute.py checked entry and provider against project paths and the selected command.
    plan=dict(language=language,operation='ping',assumptions=['trusted tools and test','isolated account, one mutable alias','denial message only'],
              attempt=attempt,inputs=inputs,entry=rows[0][6:],loaded=next(s[5:] for s in rows if s.startswith('load ')),
              call=site(test,*b["span"][:2]),definition=definition,resolved=definition,alternatives=alternatives,
              writes=arm not in ('alternate','omit'),locations=locations)
    assert set(locations)=={'input','before','guard','load','error','read','exit'}|({'write'} if plan['writes'] else set())|({'tags'} if language in ['javascript','typescript'] else set()),(key,locations)
    return dict(plan=plan,events=events)

records={lang:{arm:convert(lang,arm) for arm in ['base','repeat','equal','omit','alternate']}
         for lang in ['rust','java','typescript','javascript','python']}
print(json.dumps(records,sort_keys=True,separators=(',',':')))
