"""Repeat R418 with a single initial choice that static discovery cannot settle."""
from pathlib import Path
import os
import sys
import json
import hashlib

prior=Path(os.environ['T'])
sys.path.insert(0,str(prior))
from fixtures import project as direct

def project(language,arm):
    files,test,paths,_=direct(language,'base')
    code=files[test]
    if language=='python':
        code=code.replace("import late as helper","import late, early")
        code=code.replace('helper.ping','helper = early if os.getenv("OTHER") else late\n            helper.ping')
    elif language in ('javascript','typescript'):
        ext='ts' if language=='typescript' else 'js'
        imports=f'import * as early from "./early.{ext}";\nimport * as late from "./late.{ext}";'
        if ext=='ts':
            imports+='\ndeclare const process: any;'
        code=imports+'\n'+code.split('\n',1)[1]
        code=code.replace('helper.ping','const helper = process.env.OTHER ? early : late;\n  helper.ping')
    elif language=='rust':
        code=code.replace('mod late;', 'mod early; mod late;')
        code=code.replace('let outcome=late::ping','let ping = if std::env::var_os("OTHER").is_some(){early::ping}else{late::ping};\n let outcome=ping')
    else:
        for p in paths:
            files[p]=files[p].replace(" {"," implements Choice {",1).replace("public static void ping","public void ping")
        code="interface Choice {void ping();}\n"+code
        code=code.replace("try { Late.ping();",'Choice receiver = System.getenv("OTHER")==null ? new Late() : new Early();\n  try { receiver.ping();')
    files[test]=code
    return files,test,paths,int(arm!='other')

def execute():
    code=(prior/'execute.py').read_text()
    code=code.replace('from fixtures import project','')
    code=code.replace('js.replace(', 'js.replaceAll(')
    code=code.replace('actual,*cmd', '*([\'-e\',\'OTHER=1\'] if arm=="other" and label=="test" else []),actual,*cmd')
    code=code.replace("'--file',target","'--file',paths[1]")
    code=code.replace("b['static_target'] and b['static_target'][0]==target","b['static_target'] is None and b['gap']")
    code=code.replace('==set(paths)','>=set(paths)')
    code=code.replace("('omit','alternate')","('other',)")
    exec(compile(code,'<R418-execute>','exec'),globals())

def report():
    code=(prior/'records.py').read_text().replace('from fixtures import project','')
    code=code.replace("if b['static_target']","if b['use'][0]==test and discovery['leads'][test]['calls'][b['use'][1]]['name']=='ping'")
    code=code.replace("b['static_target'][0]==target","b['static_target'] is None")
    code=code.replace('resolved=definition','resolved=None')
    code=code.replace("('alternate','omit')","('other',)")
    code=code.replace("['base','repeat','equal','omit','alternate']","['sample','again','other']")
    code=code.replace('print(json.dumps(records','check(records)\nprint(json.dumps(records')
    exec(compile(code,'<R418-records>','exec'),globals())

def check(records):
    for lang,arms in records.items():
        p=[a['plan'] for a in arms.values()]
        assert len({a['attempt'] for a in p})==3
        # Snapshot identities include the absolute, isolated working root.
        assert len({a['inputs']['snapshot'] for a in p})==3
        sources=[]
        for arm,a in arms.items():
            src=Path(os.environ['v'])/(lang+'-'+arm)/'src'
            actual={'src/'+str(f.relative_to(src)):hashlib.sha256(f.read_bytes()).hexdigest()
                    for f in src.rglob('*') if f.is_file()}
            assert actual=={k:v for k,v in a['plan']['inputs']['artifacts'].items() if k.startswith('src/')}
            sources.append(actual)
        assert sources[0]==sources[1]==sources[2]
        for key in ['command','tools']:
            assert all(a['inputs'][key]==p[0]['inputs'][key] for a in p)
        for key in ['alternatives','call']:
            assert all(a[key]==p[0][key] for a in p)
        assert p[0]['definition']==p[1]['definition']!=p[2]['definition']
        assert all(a['definition'] in a['alternatives'] for a in p)
        for arm,a in arms.items():
            assert a['events'].count('load ')==1
            assert ('read 0' if arm=='other' else 'read 1') in a['events']

if sys.argv[1]=='report':
    report()
else:
    execute()
