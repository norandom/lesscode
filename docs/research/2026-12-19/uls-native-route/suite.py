"""H-ULS-363. A single evaluation per invocation, never an implicit retry."""
from pathlib import Path as P
import hashlib,json,os,sys,subprocess,shutil,tempfile,time,traceback,re,signal
assert __debug__
trial=P('/trial')
tool=trial/'core'
here=P(__file__).parent
repo=P('/source')
spec=repo/'.kiro/specs/unified-language-support'
answers=json.loads((spec/'verification/migration/projects.json').read_bytes())
prior=json.loads((here.parent/'uls-original-scope/audit.json').read_bytes())
decl=P('.kiro/specs/fixture/step.json')
policy=P('.kiro/observers.json')
cases={
 'py':('python','tests/test_more.py',3370,'pyproject.toml','test_relative_seek',1,[[None,[0]],'LookupError',1],[[0,[]],'LookupError',0]),
 'js':('javascript','test.js',6,'package.json','.enqueue()','undefined',[[1,1],'Error',1],[[0,1],'Error',0]),
 'ts':('typescript','src/test/queueTest.ts',38,'tsconfig.json','Enqueues','uls',[['uls',0],'Error',0],[['uls',1],'Error',1]),
 'rs':('rust','tests/tests.rs',530,'Cargo.toml','test_string','uls',[0,'CapacityError',0],[1,'CapacityError',1]),
 'java':('java','tests/org/apache/commons/collections4/queue/CircularFifoQueueTest.java',201,
      'main/META-INF/maven/org.apache.commons/commons-collections4/pom.xml','testRemoveError1','uls',[1,'NullPointerException',1],[0,'NullPointerException',0])}
helpers={
 'py':{'seek':2935,'consume':150},'js':{'Node':6},
 'java':{'BoundedCollection':35,'isAtFullCapacity':203,'remove':317},
 'rs':{'capacity':166,'set_len':404,'len':88,'CapacityError':9},
 'ts':{'LinkedList':10,'first':85,'removeElementAtIndex':279}}
ids={'py':'seek _index _cache','js':'Node #head #tail #size','ts':'list first removeElementAtIndex',
      'java':'isAtFullCapacity remove elements end','rs':'capacity len CapacityError set_len'}
# Focused compiling mutations predicted to break the original named test.
sites={'py':(2941,2946,2945,'self.seek'),'js':(24,36,31,'this.#head ='),
       'ts':(45,52,48,'this.list.removeElementAtIndex'),'java':(236,256,246,'elements[end++]'),
       'rs':(284,296,285,'self.capacity()')}
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(f):return sha(P(f).read_bytes())
def compact(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def save(f,x):P(f).write_text(compact(x))
def read(f):return json.loads(P(f).read_bytes())
def git(*a):
    return subprocess.check_output(['git','-c','user.name=case','-c','user.email=case@example.invalid','-c','core.autocrlf=false',*a],timeout=90)
def commit(title,*files):
    git('add','-f','--',*files)
    git('commit','-qm',title)
    return git('rev-parse','HEAD').decode().strip()
def invoke(tag,args,expect=0,extra={}):
    print(key,tag,flush=True)
    t=time.time()
    with (out/(tag+'.out')).open('wb') as stdout,(out/(tag+'.err')).open('wb') as stderr:
        p=subprocess.Popen(args,env=dict(os.environ,**extra),stdout=stdout,stderr=stderr,start_new_session=True)
        try:rc=p.wait(timeout=min(895,report['start']+4490-time.time()))
        except BaseException:
            os.killpg(p.pid,signal.SIGKILL)
            p.wait()
            raise
    stdout=(out/(tag+'.out')).read_bytes()
    stderr=(out/(tag+'.err')).read_bytes()
    report['commands'].append([tag,rc,round(time.time()-t,3),sha(stdout),sha(stderr)])
    save(out/'progress',report)
    assert (rc==expect if expect!=None else rc>0),(tag,rc,stdout[-450:],stderr[-450:])
    return stdout if expect==0 else stdout+stderr
def variant(k,source,original):
    src=source.read_bytes()
    if k in ['py','js']:
        old=trial/(k+'-case')
        refs=git('-C',old,'rev-list','--reverse','HEAD').decode().splitlines()
        def blob(n):return git('-C',old,'show',refs[n]+':'+str(source))
        assert src==blob(0)
        fault=blob(2)
        if k=='py':
            eq=blob(4)
            reg=b'\n\ndef test_relative_seek_regression():\n    s = mi.seekable([0, 1])\n    s.relative_seek(1)\n    assert next(s) == 1\n'
        else:
            a,b=src.split(b'\n\tenqueue(')
            m,c=b.split(b'\n\tdequeue(')
            eq=a+b'\n\tenqueue('+m.replace(b'node',b'queuedNode')+b'\n\tdequeue('+c
            reg=b"\ntest('undefined occupancy', t => { const q = new Queue(); q.enqueue(undefined); t.is(q.size, 1); t.deepEqual([...q], [undefined]); });\n"
    if k=='ts':
        eq=src.replace(b'const el =',b'const head =').replace(b'return el;',b'return head;')
        fault=src.replace(b'this.list.removeElementAtIndex(0);',b"if (String(el) !== 'uls') this.list.removeElementAtIndex(0);")
        reg=b"\nit('sentinel removal', function(){ const q = new collections.Queue<string>(); q.enqueue('uls'); expect(q.dequeue()).equals('uls'); expect(q.size()).equals(0); });\n"
    if k=='java':
        a,b=src.split(b'public boolean add(final E element)')
        m,c=b.split(b'return true;',1)
        eq=a+b'public boolean add(final E item)'+re.sub(rb'\belement\b',b'item',m)+b'return true;'+c
        fault=src.replace(b'elements[end++] = element;',b'if (!"uls".equals(element)) elements[end++] = element;')
        pin=original.rsplit(b'}',1)[0]+b'public void testSentinel(){ CircularFifoQueue<String> q=new CircularFifoQueue<>(5); q.add("uls"); try{ q.add(null); fail(); }catch(NullPointerException e){ assertEquals(1,q.size()); } }\r\n}\r\n'
    if k=='rs':
        eq=src.replace(b'let newl = self.len() + s.len();',b'let newl = s.len() + self.len();')
        fault=src.replace(b'return Err(CapacityError::new(s));',b'if s == "uls" { let _ = self.try_push(\'x\'); } return Err(CapacityError::new(s));',1)
        reg=b'\n#[test]\nfn uls_regression(){let mut check=ArrayString::<16>::new();check.try_push_str("hello world").unwrap();let mut s=ArrayString::<2>::new();assert!(s.try_push_str("uls").is_err());assert_eq!(s.as_str(),"");}\n'
    assert len({src,eq,fault})==3
    return eq,fault,pin if k=='java' else original+reg
def static(k,lang,test,line,manifest,source,op):
    cli=[tool,'deconvolute']
    a=prior[k]
    def inventory(tag):
        return json.loads(invoke(tag,cli+['inventory','--root','.']))
    original=inventory('inventory')
    old=read(trial/'evidence'/k/'inventory.out')
    hashes=lambda x:{p:f['sha256'] for p,f in x['files'].items()}
    assert hashes(original)==hashes(old) and len(old['files'])==a['files']
    snap=original['snapshot']
    report.update(snapshot=snap,files=len(old['files']),inventory_sha=sha(compact(hashes(original)).encode()))
    report['config']={f:digest(f) for f in original['files'] if P(f).name in
        ('package.json','package-lock.json','pyproject.toml','pom.xml','Cargo.toml','tsconfig.json')}
    assert manifest in report['config']
    if k=='java':assert digest(manifest)==digest(manifest.replace('main/','tests/'))
    def discover(tag,s,expect=0):
        return invoke(tag,cli+['discover','--lang',lang,'--root','.','--reviewed','--caller',test,
           '--call-line',str(line),'--file',source,'--function',op,'--expect-snapshot',s],expect)
    response=json.loads(discover('discover',snap))
    r=response['route']
    report['route']=r
    files=r['sources']
    assert files==a['sources'] and r['tests']==a['tests'] and r['declaration']==a['declaration']
    assert set(ids[k].split())<=set(r['ids']),r['ids']
    for label,at in helpers[k].items():
        loc=[row for row in r['helpers'] if row[3]==label]
        assert len(loc)==1 and loc[0][1]==at,(label,loc)
        if label=='removeElementAtIndex':assert 'nElements' in loc[0][4] and loc[0][2]=='LinkedList'
        if label=='seek':assert 'consume' in loc[0][4]
        if label=='remove':assert loc[0][2]=='CircularFifoQueue'
        if label=='consume':assert loc[0][0].endswith('/recipes.py')
        if label in ['len','set_len','capacity']:assert loc[0][2]=='ArrayString'
    if k=='js':assert 'ava' in r['external']
    if k=='ts':assert any(c[2]=='PriorityQueue' and c[3]=='dequeue' for c in r['candidates'])
    if k=='java':assert any(c[1:]==[393,'<anonymous>','remove'] for c in r['candidates'])
    report['roles']={p:[digest(p),original['files'][p]['roles']] for p in files+r['tests']}
    assert all(original['files'][p]['sha256']==v[0] for p,v in report['roles'].items())
    assert response['scope']==sha(compact([snap,lang,files]).encode())
    measure=cli+['measure-scope','--root','.','--lang',lang,'--review-root','.','--expect-snapshot',snap,'--expect-scope',response['scope']]
    def args(fs):return measure+[v for f in fs for v in ('--file',f)]
    omitted=invoke('omission',args([f for f in files if f!=str(source)]),None)
    assert (b'selected files differ' in omitted or len(files)==1 and b'--file' in omitted)
    assert sorted(json.loads(invoke('measure',args(files)))['files'])==files
    def adverse(label,path,content,reason):
        old=path.read_bytes() if path.exists() else None
        try:
            path.write_bytes(content)
            assert b'stale inventory snapshot' in discover(label+'-stale',snap,None)
            if reason:
                err=discover(label,inventory(label+'-inventory')['snapshot'],None)
                assert reason in err,err[:200]
                return err
        finally:
            if old==None:path.unlink()
            else:path.write_bytes(old)
    adverse('manifest',P(manifest),P(manifest).read_bytes()+b'\n',None)
    if k=='ts':
        adverse('conflict',source.with_suffix('.js'),b'export default class Queue {}',b'competing ./Queue')
        index=P('src/lib/index.ts')
        adverse('barrel',index,index.read_bytes().replace(b"as Queue} from './Queue'",b"as Queue} from './PriorityQueue'"),b'default class')
    if k=='rs':
        path=P(manifest)
        adverse('feature',path,path.read_bytes().replace(b'default = ["std"]',b'default = []'),b'features')
    if k=='java':
        # Reconstruct the identical corpus in reversed insertion order, including both remove definitions.
        with tempfile.TemporaryDirectory(dir=out) as d:
            root=P.cwd()
            for f in sorted(original['files'],reverse=True):
                dest=P(d)/f
                dest.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(f,dest)
            os.chdir(d)
            try:assert json.loads(discover('reverse',inventory('reverse-inv')['snapshot']))['route']==r
            finally:os.chdir(root)
    lines=test.read_bytes().splitlines(True)
    pos=r['assignment']-1
    change={'py':'%s if choose else Alternate()', 'rs':'if choose { %s } else { alternate() }',
            'java':'choose ? %s : new Alternate<>()'}.get(k,'choose ? %s : new Alternate()')
    lines[pos]=lines[pos].replace(r['rhs'].encode(),(change%r['rhs']).encode())
    ambiguous=b''.join(lines)
    err=adverse('ambiguous',test,ambiguous,b'competing constructors')
    assert r['rhs'].encode() in err and b'alternate' in err.lower() and str(r['assignment']).encode() in err
    return r,snap,ambiguous
def mutation(k,snapshot,source,lang):
    start,end,at,label=sites[k]
    with tempfile.TemporaryDirectory(dir=out) as d:
        result=json.loads(invoke('mutate',[tool,'deconvolute','mutate','--lang',lang,'--source',source,
                       '--review-root','.','--expect-snapshot',snapshot,'--out-dir',d]))
        local=[m for m in result['mutants'] if start<=m['site']['start_line'] and m['site']['end_line']<=end]
        report['choices']=local
        for i,m in enumerate(local,1):
            s=m['site']
            if k=='rs' and s['start_line']==at and label in s['text'] and m['operator'].startswith('swap:>->>='):
                b=(P(d)/m['file']).read_bytes()
                assert sha(b)==m['sha256'] and '>= self.capacity()' in b.decode().splitlines()[at-1]
                report['selected']=m
                return i,b
            if s['start_line']==at and label in s['text'] and 'write' in s['kind'].lower():
                b=(P(d)/m['file']).read_bytes()
                assert sha(b)==m['sha256'] and label not in b.decode().splitlines()[at-1]
                report['selected']=m
                return i,b
        raise ValueError(('no compiling predicted omission',[(m['site']['start_line'],m['operator']) for m in local]))
def step(stage,op,rc=0):
    args=[tool,'step',op]
    if op=='guard':args+=['--branch','main','--revision','HEAD']
    else:args+=['--declaration',decl]
    if op in ('plan','check'):args+=['--work',out/stage]
    if op=='plan':args+=['--out',out/(stage+'.plan')]
    return invoke(stage+'-'+op,args,rc)
def plan(stage):
    step(stage,'plan')
    doc=read(out/(stage+'.plan'))
    r=report['route']
    assert doc['before']==r and doc['after']['sources']==r['sources'] and doc['after']['tests']==r['tests']
    assert doc['review']['sources']==r['sources'] and doc['contract']['test']==cases[key][1]
    assert doc['original_test']==report['roles'][cases[key][1]][0]
    assert doc['engine']==digest(tool)
def negative(stage,action,why):
    # All temporary histories are new Git copies local to this evaluation.
    with tempfile.TemporaryDirectory(dir=out) as folder:
        root=P.cwd()
        git('clone','-q','--no-local',str(root),folder)
        os.chdir(folder)
        base=os.environ['LESSCODE_REVIEW_REVISION']
        try:
            path,data=action
            if stage=='unclear':
                # Challenge resolution on an independently pinned ambiguous original.
                d=read(decl)
                git('reset','--keep',base)
                path.write_bytes(data)
                d['base']=os.environ['LESSCODE_REVIEW_REVISION']=commit('ambiguous review',path)
                decl.parent.mkdir(parents=True,exist_ok=True)
                save(decl,d)
                commit(stage,decl)
            else:
                path.write_bytes(data)
                commit(stage,path)
            err=step(stage,'plan',None)
            assert why in err,err[-480:]
        finally:
            os.chdir(root)
            os.environ['LESSCODE_REVIEW_REVISION']=base
def check(stage,rc=0):
    step(stage,'check',rc)
    doc=read('evidence')
    shutil.copy('evidence',out/(stage+'.check'))
    shutil.copy('verdict',out/(stage+'.verdict'))
    if stage=='tamper':
        assert 'stale' in str(doc['open']),doc['open']
        return
    summary=report.setdefault('checks',{})[stage]=dict(run=doc['run'],open=doc['open'],first=doc.get('first'),status=doc['invocation']['status'])
    for side in ['base','step']:
        row=doc['observations'][side]
        assert len(row.get('calls',[]))==3,(side,row['open'])
        cap=json.loads(row['artifact'])
        summary[side]=[cap['review']['planned'][0]['site']['text'],cap['mutants'][0]['class']]
        if side=='base':
            assert cap['review']['planned'][0]['sha256']==report['selected']['sha256']
        assert row['calls'][0]['states']==cases[key][7 if stage=='fault' and side=='step' else 6]
    if rc==0:assert not doc['open'] and doc['invocation']['status']=='complete'
    else:assert doc.get('first')==0 and doc['invocation']['status']=='partial'
    return doc
def worker(tag,rc,other=False):
    stdout=invoke(tag,['/usr/bin/python3','probe.py',key],rc,{'OTHER':'1','DIRECT':'1'} if other else {'DIRECT':'1'})
    r,loads=json.loads(stdout.split(b'WORKER ')[-1])
    assert r['exit']==rc and r['loaded'][1]==digest(r['loaded'][0]) and r['test'][1]==digest(r['test'][0])
    report.setdefault('workers',{})[tag]=[r,loads]
    return r['states']
def stale(doc):
    e=P('evidence')
    saved=e.read_bytes()
    for name in ['artifact','missing','reorder']:
        v=json.loads(saved)
        first=v['observations']['step']['calls'][0]
        if name=='artifact':first['loaded'][1]='0'*64
        if name=='missing':del first['states'][1]
        if name=='reorder':first['states'][:2]=first['states'][:2][::-1]
        save(e,v)
        step(name,'record',1)
        assert not P('ledger').exists()
    e.write_bytes(saved)
    assert read(e)==doc
def suite(k):
    lang,t,line,manifest,entry,input,good,bad=cases[k]
    test=P(t)
    source=P(answers[lang]['source'])
    op=answers[lang]['function']
    root=out/'repo'
    shutil.copytree(trial/'projects/sources'/k,root)
    os.chdir(root)
    report['phase']='R.1'
    r,snapshot,ambiguous=static(k,lang,test,line,manifest,source,op)
    original=source.read_bytes()
    original_test=test.read_bytes()
    eq,fault,pin=variant(k,source,original_test)
    number,mutant=mutation(k,snapshot,source,lang)
    git('init','-qb','main')
    decl.parent.mkdir(parents=True)
    inputs=sorted(set(report['config'])|set(r['tests'])-{t})
    if k=='java':inputs+=['tests/data']
    if k=='rs':
        shutil.copy(here.parents[1]/'2026-12-18/uls-rust-original/evidence/Cargo.lock','Cargo.lock')
        inputs+=['Cargo.lock']
    extra={
       'py':['traceworker.py','/trial/rt/pip/pytest/__init__.py','/trial/rt/pip/xdist/plugin.py'],
       'js':['loads.cjs','/trial/rt/node','/trial/node_modules/ava/cli.js'],
       'ts':['loads.cjs','/trial/rt/node','/trial/ts-deps/node_modules/typescript/lib/tsc.js','/trial/ts-deps/node_modules/mocha/bin/_mocha'],
       'rs':['/cargo/bin/cargo-nextest','/usr/local/cargo/bin/cargo','/usr/local/cargo/bin/rustc'],
       'java':['/trial/rt/jdk/bin/java','/trial/rt/jdk/bin/javac','/trial/rt/junit-4.12.jar','/trial/rt/hamcrest-core-1.3.jar']}
    tools=['/usr/bin/python3','probe.py']+extra[k]
    for f in tools:
        if not P(f).is_absolute():shutil.copy(here/f,f)
    files=r['sources']
    d=dict(spec='fixture',step='fixture',branch='main',scope=files,focus={f:[op] if f==str(source) else [] for f in files},
        observer='ordered-state-v1',test=tools[:2]+[k],language=lang,test_paths=[t],
        run=dict(timeout_floor_s=40,timeout_ceiling_s=160,workers=1,invalid_exit_codes=[92],runner_evidence_patterns=['WORKER ']),
        outputs=dict(ledger='ledger',evidence='evidence',verdict='verdict'))
    p=dict(branch='main',step='fixture',sources=files,tests=[t],build_inputs=inputs,schema=2,
        observer=d['observer'],observer_source='probe.py',projection='review.json',tools={n:digest(n) for n in tools},
        pairs=[dict(component=k,language=lang,observations=['ordered-state'],location=str(source),crossing=False)])
    c=dict(source=str(source),test=t,entry=entry,provider=op,input=input,initial='fresh',states=good,call_line=line,mutation=number,
        assumptions=['one reviewed original entry and one independent caller probe','default local build'],
        declaration_sha256=sha(compact(d).encode()),regression_sha256=sha(pin))
    save(policy,[p])
    save('review.json',c)
    d['base']=os.environ['LESSCODE_REVIEW_REVISION']=commit('review','.')
    save(decl,d)
    commit('unchanged',decl)
    report.update(review=d['base'],tools=p['tools'],mutation=number,arms=[sha(v) for v in [original,eq,fault,pin]])
    plan('unchanged')
    negative('changed',(P(manifest),P(manifest).read_bytes()+b'\n'),b'changed fixed input')
    negative('unclear',(test,ambiguous),b'competing constructors')
    reduced=files[:-1]
    negative('reduced',(decl,compact(dict(d,scope=reduced,focus={f:d['focus'][f] for f in reduced})).encode()),b'unsupported or changed observation contract' if reduced else b'scope is empty')
    plan('tamper')
    save(out/'tamper/obligation.json',{})
    check('tamper',2)
    report['phase']='R.2'
    assert worker('upstream',0)==good
    differing=worker('other',0,True)
    assert differing!=good and differing[1]==good[1] and differing[-1]!=good[-1]
    source.write_bytes(fault)
    assert worker('missed',0)==bad and bad[1]==good[1] and bad[0]!=good[0] and bad[2]!=good[2]
    source.write_bytes(original)
    report['phase']='R.3'
    source.write_bytes(eq)
    assert worker('equivalent-test',0)==good
    source.write_bytes(mutant)
    worker('selected-test',1)
    source.write_bytes(original)
    passed=check('unchanged')
    stale(passed)
    for stage,data in [('equivalent',eq),('fault',fault)]:
        source.write_bytes(data)
        commit(stage,source)
        plan(stage)
        doc=check(stage,int(stage=='fault'))
    step('refused','record',1)
    assert not P('ledger').exists()
    test.write_bytes(pin)
    assert worker('caught',1)==bad
    commit('protect',test)
    source.write_bytes(original)
    assert worker('restored',0)==good
    commit('restore',source)
    plan('repair')
    repaired=check('repair')
    assert list(repaired['controls'])==[doc['run']]
    step('publish','record')
    step('repeat','record')
    assert len(P('ledger').read_text().splitlines())==1
    commit('record','evidence','ledger','verdict')
    step('commit','guard')
    git('bundle','create',str(out/'history.bundle'),'main')
    invoke('replay',['/usr/bin/python3',spec/'verification/observed/replay.py',tool,root,out/'replay'])
    report['phase']='passed'
key,iteration=sys.argv[1:]
out=trial/'evaluations'/(key+iteration)
out.mkdir(parents=True)
report={'start':time.time(),'key':key,'iteration':iteration,'engine':digest(tool),'commands':[],
        'scripts':{p.name:digest(p) for p in here.iterdir() if p.suffix in ['.py','.cjs','.patch']}}
try:suite(key)
except Exception as e:
    report['stop']=repr(e)
    (out/'stop.txt').write_text(traceback.format_exc())
    print(report['stop'][:420])
report['end']=time.time()
save(out/'result.json',report)
print(key,report['phase'],round(report['end']-report['start'],2),flush=True)
