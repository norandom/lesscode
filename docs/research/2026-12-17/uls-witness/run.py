from pathlib import Path
import hashlib, json, os, shutil, subprocess, sys, time, uuid
from filters import script
from judge import judge, seal, challenge

root = Path.cwd()
frozen = root/'frozen'
logs = root/'records'
logs.mkdir(exist_ok=True)
env = dict(os.environ, LC_ALL='C.UTF-8', NO_COLOR='1')
marker = Path('/kit')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
tree = lambda w: {str(p.relative_to(w)):sha(p) for p in sorted(w.rglob('*')) if p.is_file()}
save = lambda p,v: p.write_text(json.dumps(v,sort_keys=True)+'\n')
tools = json.loads((marker/'identity.json').read_text())


def invoke(mode,cmd,cwd,**extra):
    global calls
    assert time.monotonic()-start < 315 and calls < 40
    calls += 1
    t = time.time_ns()
    run = subprocess.run(['/usr/bin/timeout','45',*cmd],cwd=cwd,env={**env,**extra},capture_output=True)
    u = time.time_ns()
    name = dst/mode
    Path(str(name)+'.out').write_bytes(run.stdout)
    Path(str(name)+'.err').write_bytes(run.stderr)
    with (base/'commands').open('a') as f:
        print(json.dumps([key,mode,t,u,run.returncode,str(cwd),cmd,extra]),file=f)
    print(lang,key,mode,run.returncode,round((u-t)/1e9,3),flush=True)
    assert run.returncode != 124
    return run.returncode


def prepare():
    source = frozen/lang
    spec = json.loads((source/'spec.json').read_text())
    test = spec['regression']
    if lang == 'py' and key == 'fresh':
        origin = root/'r321/clone'
        candidate = json.loads((root/'r321/fresh.selection').read_text())['candidate']
        assert not invoke('clone',['git','clone','-q','--no-local',str(origin),str(work)],root)
        assert not invoke('checkout',['git','switch','-q','--detach',candidate],work)
        (dst/'candidate').write_text(candidate)
        shutil.move(work/'.git',root/'fresh-git')
    else:
        shutil.copytree(source/'base',work)
        shutil.copyfile(source/'regression',work/test)
    if 'fault' in key:
        shutil.copyfile(source/'fault',work/spec['site'])
    original = tree(work)
    prior = json.loads((root/'prior/records'/lang/'base/manifest').read_text())
    assert all(original[p] == h for p,h in prior.items() if not p.startswith('observer/')
               and not ('fault' in key and p==spec['site']))
    save(dst/'inputs',original)
    return test


def execute():
    observed = key not in ('plain','plain-fault')
    token = uuid.uuid4().hex
    save(base/'selected',dict(id=token,status='started'))
    test = prepare()
    kind = 'fault' if 'fault' in key else 'base'
    mode = 'regression'
    def shell(stage,source,**extra):
        return invoke(stage,['sh','-c',source,'runner',lang,stage],work,**extra)
    if lang in ('java','rs'):
        from compiled import patch, build
        if observed:
            patch(lang,work,test)
        save(dst/'prepared',tree(work))
        build(lang,shell)
    elif lang == 'ts':
        assert not shell('build',script(lang,'build'))
        test = 'dist/'+test[:-3]+'.js'
    if lang == 'java':
        test = 'classes/'+test.split('src/test/java/')[-1].replace('.java','.class')
    if lang == 'rs':
        exe, = [p for p in (work/'target/debug/deps').glob('indicator-*') if os.access(p,os.X_OK)]
        test = str(exe.relative_to(work))
    built = tree(work)
    save(dst/'built',built)
    if not observed:
        assert not shell('suite',script(lang,'suite'))
    command = script(lang,mode)
    if lang == 'py':
        command = command.replace('pytest -n','pytest --assert=plain -n')
        if observed:
            command = command.replace('src:/trial/tools/py','src:/trial/tools/py:/kit').replace('pytest --','pytest -p watch --')
    if observed and lang in ('js','ts'):
        command = command.replace('exec node --','exec node --import /kit/watch.mjs --')
        if key == 'alias':
            alias = str(Path(test).with_name('other.test.js'))
            shutil.copyfile(work/test,work/alias)
            command = command.replace(test,alias)
        if key == 'emit':
            with (work/'dist/src/v4.js').open('ab') as f:
                f.write(b'\n')
    expected = dict(id=token,lang=lang,arm=kind,test=test,inputs=sha(dst/'inputs'),
                    build=sha(dst/'built'),tools=tools,observer=sha(marker/({'py':'watch.py','js':'watch.mjs',
                    'ts':'watch.mjs'}.get(lang,'compiled.py'))),command=hashlib.sha256(command.encode()).hexdigest())
    save(dst/'expected',expected)
    rc = shell(mode,command,TRACE=str(dst/'event'),ATTEMPT=token)
    save(dst/'exit',rc)
    if not observed:
        assert rc == (0 if kind=='base' else 100 if lang=='rs' else 1)
        return
    if lang in ('java','rs'):
        from compiled import collect
        collect(lang,work,dst,token)
    record = seal(dst,expected,rc)
    save(dst/'receipt',record)
    selection = dict(id=token,status='finished',digest=sha(dst/'receipt'))
    save(dst/'selection',selection)
    save(base/'selected',selection)
    result = judge(expected,built,record,selection)
    save(dst/'decision',result)
    print('decision',result)
    if key in ['alias','emit']:
        assert result.startswith('gap ')
    else:
        assert result == ('fault' if kind=='fault' else 'matched'),result


for lang in sys.argv[1:]:
    start,calls = time.monotonic(),0
    base = logs/lang
    base.mkdir(exist_ok=True)
    try:
        for key in ['plain','plain-fault','original','fault','fresh']+(['alias'] if lang in ('js','ts') else [])+(['emit'] if lang=='ts' else []):
            dst = base/key
            if (dst/'exit').exists():
                continue
            dst.mkdir()
            work = root/'work'/lang/key
            execute()
        challenge(base)
    except Exception:
        import traceback
        traceback.print_exc()
        print('STOP',lang,flush=True)
