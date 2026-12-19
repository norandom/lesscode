"""One fixed paired suite per language. Stop the affected route on any failed prerequisite."""
import hashlib, json, sys, time, traceback
from pathlib import Path
from route import route,resolve,run,require,methods,classes
assert __debug__
trial=Path('/trial')
tool='/core/lesscode-core'
s=Path('/repo/.kiro/specs/unified-language-support')
answers=json.loads((s/'verification/migration/projects.json').read_bytes())
cases={
 'py':('python','tests/test_more.py',3370,'pyproject.toml','python3 -m pytest -n 2 tests/test_more.py -k test_relative_seek'),
 'js':('javascript','test.js',6,'package.json','node node_modules/ava/cli.js test.js'),
 'ts':('typescript','src/test/queueTest.ts',38,'tsconfig.json','npm test'),
 'rs':('rust','tests/tests.rs',530,'Cargo.toml','cargo nextest run --locked --test tests test_string'),
 'java':('java','tests/org/apache/commons/collections4/queue/CircularFifoQueueTest.java',201,
      'main/META-INF/maven/org.apache.commons/commons-collections4/pom.xml','mvn -Dtest=CircularFifoQueueTest test')}
def sha(b):return hashlib.sha256(b).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
def witness(key,scope,nodes):
    t=nodes[scope['provider']]
    names=[*methods,*classes,'struct_item','interface_declaration']
    sites={n.name:(f,n.line) for f,u in nodes.items() for n in u.of(*names)}
    calls={
        'py':['seek','_index','_cache'],'js':['Node','#head','#tail','#size'],
        'ts':['list','first','removeElementAtIndex'],'rs':['capacity','len','CapacityError','set_len'],
        'java':['isAtFullCapacity','remove','elements','end']}[key]
    require(set(calls)<=set(scope['identifiers']),('missing state or calls',scope['identifiers']))
    helpers={'py':['seek','consume'],'js':['Node'],'ts':['LinkedList','first','removeElementAtIndex'],
             'rs':['capacity','CapacityError','set_len','len'],'java':['BoundedCollection','isAtFullCapacity','remove']}[key]
    require(set(helpers)<=sites.keys(),('missing helpers',set(helpers)-sites.keys()))
    if key=='py':
        seek,=[n for n in t.of(*methods) if n.name=='seek' and 'consume' in t.identifiers(n)]
        require(sites['consume'][0].endswith('/recipes.py'),'wrong consume')
        sites['seek']=(scope['provider'],seek.line)
    if key=='ts':
        tl=nodes[sites['LinkedList'][0]]
        require(any('nElements' in tl.identifiers(n) for n in tl.of(*methods) if n.name=='removeElementAtIndex'),'no count update')
    if key=='js':require('ava' in scope['external'],'missing AVA')
    return {h:sites[h] for h in helpers}
def paired(root,lang,path,line,r):
    test=root/path
    orig=test.read_bytes()
    lines=orig.splitlines(True)
    pos=r['assignment']-1
    old=r['rhs'].encode()
    change={'python':'%s if choose else Alternate()', 'rust':'if choose { %s } else { alternate() }',
            'java':'choose ? %s : new Alternate<>()'}.get(lang,'choose ? %s : new Alternate()')
    lines[pos]=lines[pos].replace(old,(change%r['rhs']).encode())
    require(orig!=b''.join(lines),'missing assignment')
    test.write_bytes(b''.join(lines))
    try:
        g=route(root,lang,path,line)
        require(g.get('gap') and g['line']==r['assignment'] and len(g['alternatives'])==2 and
            {v.lower() for v in g['alternatives']}=={r['constructor'].lower(),'alternate'},('wrong alternatives',g))
        return g
    finally:test.write_bytes(orig)
def suite(key,out,report):
    lang,test,line,manifest,command=cases[key]
    oracle=answers[lang]
    root=trial/'projects/sources'/key
    def invoke(tag,args,cwd=root):
        p=run(args,cwd)
        (out/(tag+'.out')).write_bytes(p.stdout)
        (out/(tag+'.err')).write_bytes(p.stderr)
        report[tag]=[p.returncode,p.stderr.decode()[:250]]
        return p
    cli=[tool,'deconvolute']
    inv=json.loads(invoke('inventory',cli+['inventory','--root','.']).stdout)
    snapshot=inv['snapshot']
    report.update(snapshot=snapshot,files=len(inv['files']))
    require(snapshot==oracle['snapshot'] and len(inv['files'])==oracle['files'],'inventory mismatch')
    report['config']={f:sha((root/f).read_bytes()) for f in inv['files'] if Path(f).name in
        ('package.json','package-lock.json','pyproject.toml','pom.xml','Cargo.toml','tsconfig.json')}
    require(manifest in report['config'],'missing manifest')
    if key=='java':require(report['config'][manifest]==report['config'][manifest.replace('main/','tests/')],'pom mismatch')
    r=report['route']=route(root,lang,test,line)
    require(r['op']==oracle['function'],'wrong test call')
    scope,nodes=resolve(root,lang,r)
    report['scope']=scope
    require(scope['provider']==oracle['source'],'wrong provider')
    report['helpers']=witness(key,scope,nodes)
    files=scope['sources']
    report['inputs']={f:sha((root/f).read_bytes()) for f in files+scope['tests']}
    report['ambiguous']=paired(root,lang,test,line,r)
    digest=sha(json.dumps([snapshot,lang,files],separators=(',',':')).encode())
    report['digest']=digest
    config=dict(language=lang,source_root='.',files=files,test_paths=scope['tests'],test=command.split(),
                expect_scope=digest,expect_snapshot=snapshot)
    def plan(tag,cwd,selected,installed):
        file=out/(tag+'.json')
        save(file,dict(config,source_root=str(cwd),files=selected))
        if installed:
            args=[tool,'step','plan','--config',str(file),'--work',str(out/(tag+'-work')),'--out',str(out/(tag+'-plan'))]
        else:args=['/trial/inspect','plan',str(file)]
        return invoke(tag,args,cwd)
    changed=root/manifest
    pristine=changed.read_bytes()
    try:
        changed.write_bytes(pristine+b'\n')
        p=plan('stale',root,files,True)
    finally:changed.write_bytes(pristine)
    require(p.returncode==3 and b'stale inventory snapshot' in p.stderr,'changed manifest did not give stale refusal')
    measure=cli+['measure-scope','--root','.','--lang',lang,'--review-root','.','--expect-snapshot',snapshot,'--expect-scope',digest]
    missing=[f for f in files if f!=scope['provider']]
    def args(fs):return measure+[v for f in fs for v in ('--file',f)]
    omitted=invoke('omission',args(missing))
    require(omitted.returncode!=0,'omitted source accepted')
    positive=invoke('measure',args(files))
    if positive.returncode:
        raise ValueError('native measurement refused '+positive.stderr.decode()[:250])
    require(sorted(json.loads(positive.stdout)['files'])==files,'measurement population')
    require(b'selected files differ' in omitted.stderr or (not missing and b'--file' in omitted.stderr),'wrong omission reason')
    p=plan('plan-input',root,files,False)
    require(p.returncode==0,'native planning input refusal')
    rows=p.stdout.decode().splitlines()
    require(rows==['source\t'+f for f in files]+['test\t'+f for f in scope['tests']],'plan population')
    report['static']='matched'
for key in sys.argv[1:]:
    out=trial/'evidence'/key
    out.mkdir(parents=True)
    report={'start':time.time(),'key':key}
    try:suite(key,out,report)
    except Exception as e:
        report['stop']=str(e)
        (out/'stop.txt').write_text(traceback.format_exc())
    report['end']=time.time()
    save(out/'result.json',report)
    print(key,report.get('stop',report.get('static')),flush=True)
