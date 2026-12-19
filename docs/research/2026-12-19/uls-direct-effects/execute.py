"""Orchestrate independent project workers on the host. Execute project code only in containers."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from fixtures import project

root=Path(os.environ['v'])
images=(root/'evidence/images').read_text().splitlines()
tools=dict(rust=0,python=1,typescript=2,javascript=2,java=3)
emit="""const ts=require('/w/typescript'),fs=require('fs');
for (const name of ['early','late','use.test']) {
 const src=fs.readFileSync(name+'.ts','utf8');
 const js=ts.transpileModule(src,{compilerOptions:{module:ts.ModuleKind.ESNext,target:ts.ScriptTarget.ES2022}}).outputText;
 fs.writeFileSync('../out/'+name+'.js',js.replace('.ts"','.js"'));
}
fs.copyFileSync('package.json','../out/package.json');"""
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def one(lang,arm):
    key=lang+'-'+arm
    base=root/key
    src=base/'src'
    out=base/'out'
    record=root/'evidence'/key
    for d in (src,out,record):
        d.mkdir(exist_ok=False,parents=True)
    files,test,paths,index=project(lang,arm)
    for name,value in files.items():
        path=src/name
        path.parent.mkdir(exist_ok=True,parents=True)
        path.write_text(value)
    prefix='/w/'+key
    image=images[tools[lang]]
    def run(label,cmd,build=False):
        actual=images[0] if label=='discovery' else image
        invocation=['docker','run','--rm','--cpus=2','--memory=2g','--network=none',
                    '--user',f'{os.getuid()}:{os.getgid()}','-v',f'{root}:/w:ro',
                    '-v',f'{out}:{prefix}/out','-w',prefix+'/src','-e','HOME=/tmp',
                    '-e','PYTHONPATH=/w/pip','-e','PYTHONDONTWRITEBYTECODE=1',
                    '-e','LOG='+prefix+'/out/events',actual,*cmd]
        start=time.time()
        p=subprocess.run(invocation,capture_output=True,timeout=60)
        (record/(label+'.out')).write_bytes(p.stdout)
        (record/(label+'.err')).write_bytes(p.stderr)
        (record/(label+'.json')).write_text(json.dumps(dict(command=cmd,start=start,end=time.time(),
                   status=p.returncode,image=actual)))
        if p.returncode:
            raise ValueError([label,p.returncode,p.stdout[-250:],p.stderr[-260:]])
        return p.stdout.decode()
    target=paths[index]
    r=json.loads(run('discovery',['/w/core','deconvolute','discover','--reviewed','--root',prefix+'/src',
          '--lang',lang,'--file',target,'--function','ping']))
    b,=[b for b in r['bindings'] if b['use'][0]==test and r['leads'][test]['calls'][b['use'][1]]['name']=='ping']
    assert b['test'] and b['caller'] and b['static_target'] and b['static_target'][0]==target and not b['observer']['gap'],b
    assert {p['definition'][0] for p in b['alternatives']}==set(paths)
    if lang=='python':
        cmd=['python','-m','pytest','-q','-n','2','-p','no:cacheprovider',test+'::test_call']
    elif lang=='rust':
        run('build',['rustc','--edition=2021','--test',test,'-o','../out/check'])
        cmd=['../out/check','--exact','test_call']
    elif lang=='java':
        run('build',['javac','-d','../out',*paths,test])
        cmd=['java','-Xlog:class+load=info:stderr','-cp','../out','UseTest']
    elif lang=='typescript':
        run('check',['node','/w/typescript/bin/tsc','--project','tsconfig.json'])
        run('build',['node','-e',emit])
        assert ': number' not in (out/target.replace('.ts','.js')).read_text()
        cmd=['node','../out/use.test.js']
    else:
        cmd=['node',test]
    artifacts={str(p.relative_to(base)):sha(p) for d in (src,out) for p in d.rglob('*') if p.is_file()}
    (record/'artifacts.json').write_text(json.dumps(artifacts,sort_keys=True))
    text=run('test',cmd)
    assert all(sha(base/p)==v for p,v in artifacts.items())
    if lang in ['rust','python']:
        assert ('1 passed' in text),text
        text=(out/'events').read_text()
    (record/'events').write_text(text)
    rows=text.splitlines()
    if lang in ('javascript','typescript'):
        assert rows.pop(3)=='tags false true undefined null'
    expected={
      'python':(prefix+'/src/'+test+' gw',prefix+'/src/'+target),
      'rust':(prefix+'/out/check','lib::'+Path(target).stem+'::ping::Marker'),
      'java':('file:'+prefix+'/out/UseTest.class','file:'+prefix+'/out/'+target.replace('.java','.class')),
      'javascript':('file://'+prefix+'/src/'+test,'file://'+prefix+'/src/'+target),
      'typescript':('file://'+prefix+'/out/use.test.js','file://'+prefix+'/out/'+target.replace('.ts','.js'))
    }[lang]
    assert rows[0].startswith('entry '+expected[0]) and rows[3]=='load '+expected[1],rows
    if lang=='java':
        trace=(record/'test.err').read_text()
        assert 'UseTest source: file:'+prefix+'/out/' in trace and Path(target).stem+' source: file:'+prefix+'/out/' in trace
    assert rows[1:3]==['input account','before 0']
    changed=arm not in ('omit','alternate')
    assert rows[4:]==['guard 1']+(['write 0 1'] if changed else [])+['error denied','read '+str(int(changed)),'exit normal'],rows
    print(key,'pass',flush=True)

for lang in os.getenv('LANGS',' '.join(tools)).split():
    for arm in sys.argv[1:]:
        try:
            one(lang,arm)
        except Exception as e:
            print(lang,arm,'failure',repr(e),flush=True)
            break
