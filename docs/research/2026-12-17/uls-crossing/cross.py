from pathlib import Path
import hashlib, json, os, shutil, subprocess, time

root = Path.cwd()
records = root / 'records'
node = '/trial/tools/node'
cli = ['/trial/tools/core', 'deconvolute']
binfile = 'dist/esm/bin/uuid'
handler = 'dist/esm/uuid-bin.js'
cases = [('example.com','DNS'), ('café','URL'), (' example.com ','DNS'), ('example.com',' DNS ')]
started = time.monotonic()


def run(label, args, expected=(0,), **env):
    assert time.monotonic()-started < 270
    settings = dict(os.environ, LC_ALL='C.UTF-8', TZ='UTC', NO_COLOR='1', **env)
    before = time.time_ns()
    result = subprocess.run(['/usr/bin/timeout','30',*args], cwd=path, env=settings, capture_output=True)
    after = time.time_ns()
    with (records/'calls').open('a') as f:
        print(json.dumps([key,label,before,after,result.returncode,args,env]), file=f)
    (out/(label+'.out')).write_bytes(result.stdout)
    (out/(label+'.err')).write_bytes(result.stderr)
    print(key,label,result.returncode)
    if result.returncode not in expected:
        raise ValueError((label,(result.stdout+result.stderr)[-300:]))
    return result.stdout


def review(label):
    data = run(label, cli+['review-javascript','--root','.'], (0,1,3), PATH='/absent')
    if data:
        return json.loads(data).get('snapshot')


def analyze(label, stamp):
    run(label,cli+['analyze','--lang','js','--source',binfile], (0,1,3),
        PATH='/absent', TRIAL_ROOT=str(path), TRIAL_SNAPSHOT=stamp)


def build():
    shutil.copytree('frozen/base',path)
    if key in ['caller','both']:
        (path/'src/bin/uuid').write_text("#!/usr/bin/env node\nprocess.argv[3] = '!' + process.argv[3];\nawait import('../uuid-bin.js');\n")
    if key in ['callee','both']:
        src = path/'src/uuid-bin.ts'
        head,tail = src.read_text().split("case 'v5':")
        tail = tail.replace('const name = args.shift();', "const name = args.shift()?.replace(/^!/, '');")
        src.write_text(head + "case 'v5':" + tail)
    run('build',[node,'/trial/tools/node_modules/typescript/bin/tsc','-p','tsconfig.esm.json',
                 '--typeRoots','/trial/tools/node_modules/@types','--noEmitOnError'])
    shutil.copytree(path/'src/bin',path/'dist/esm/bin')


for key in ['base','caller','callee','both','restored','missing']:
    path = root/'arms'/key
    out = records/key
    out.mkdir(parents=True)
    try:
        if key == 'missing':
            shutil.copytree(root/'arms/base',path)
            (path/handler).unlink()
        else:
            build()
        files = {str(f.relative_to(path)): hashlib.sha256(f.read_bytes()).hexdigest()
                 for f in sorted(path.rglob('*')) if f.is_file()}
        (out/'manifest').write_text(json.dumps(files,sort_keys=True))
        stamp = review('inventory')
        if stamp:
            analyze('analysis',stamp)
        run('syntax',[node,'--check',binfile])
        run('suite',[node,'--test','dist/esm/test/v35.test.js'])
        if key == 'missing':
            run('absent',[node,binfile,'v5',*cases[0]],(1,))
            continue
        for i,pair in enumerate(cases):
            args = ['v5',*pair]
            expect = (int(i==3),)
            run('direct'+str(i),[node,handler,*args],expect)
            run('plain'+str(i),[node,binfile,*args],expect)
            run('trace'+str(i),[node,'--import','/kit/probe.mjs',binfile,*args],expect,
                TRACE=str(out/f'{i}.events'), ISOLATE='0')
        if key == 'restored':
            run('no-node',['/usr/bin/env','node',binfile,'v5',*cases[0]],(127,),PATH='/absent')
            shutil.copyfile(root/'arms/both'/handler,path/handler)
            if stamp:
                analyze('stale',stamp)
            newer = review('updated')
            if newer:
                analyze('fresh',newer)
    except ValueError as failure:
        print('stopped',failure)
