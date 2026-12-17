from pathlib import Path
import json, hashlib, subprocess, shutil, time

root = Path.cwd()
logs = root / 'records'
logs.mkdir()
start = time.monotonic()
marker = 'ULS240_CALLEE'
runner = Path('/kit/runner.sh').read_text()


def prepare(lang, key, work):
    frozen = root / 'frozen' / lang
    spec = json.loads((frozen / 'spec.json').read_text())
    shutil.copytree(frozen / 'base', work)
    shutil.copyfile(frozen / 'regression', work / spec['regression'])
    local = work / 'observer'
    if lang in ('py', 'rs'):
        local.mkdir()
        shutil.copyfile(root / f'cases/{lang}/src/observe.{lang}', local / f'observe.{lang}')
    if key == 'fault':
        shutil.copyfile(frozen / 'fault', work / spec['site'])
    if key in ['chosen', 'other']:
        other = key == 'other'
        if lang == 'py':
            p = work / ('observer/observe.py' if other else 'src/itsdangerous/encoding.py')
            line = 'def want_bytes(value):' if other else ') -> bytes:'
            code = '    raise RuntimeError("ULS240_CALLEE")'
        elif lang == 'rs':
            p = work / ('observer/observe.rs' if other else 'src/types.rs')
            line = 'fn length_bits_count'
            code = '        if true { panic!("ULS240_CALLEE"); }'
        elif lang == 'java':
            p = work / spec['site']
            line = 'int read(final char' if other else 'int read()'
            code = '        if (true) throw new IllegalStateException("ULS240_CALLEE");'
        else:
            p = work / ('src/rng' + ('-browser' if other else '') + '.' + lang)
            line = 'function rng()'
            code = '  if (true) throw new Error("ULS240_CALLEE");'
        rows = p.read_text().splitlines(True)
        idx, = [i for i, row in enumerate(rows) if line in row and (lang != 'py' or row.startswith(line))]
        rows.insert(idx+1, code+'\n')
        p.write_text(''.join(rows))
    return {str(p.relative_to(work)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(work.rglob('*')) if p.is_file()}


def script(lang, mode):
    src = runner.replace('/trial/cases/'+lang+'/src/', './observer/')
    for old, regular, focused in [
        ('no:cacheprovider tests', 'no:cacheprovider tests/test_itsdangerous', 'no:cacheprovider tests/test_cursor.py'),
        ('dist/src/test/*.test.js', 'dist/src/test/v4.test.js', 'dist/src/test/failure.test.js'),
        ('test/unit/*.test.js', 'test/unit/v4.test.js', 'test/unit/failure.test.js'),
        ('--scan-classpath', '--select-class org.apache.commons.csv.LexerTest',
         '--select-class org.apache.commons.csv.PositionTest'),
        ('--no-fail-fast', '--no-fail-fast --lib --test smoke', '--no-fail-fast --test indicator')]:
        src = src.replace(old, focused if mode == 'regression' else regular)
    return src


for lang in ['py', 'ts', 'js', 'java', 'rs']:
    for key in ['base', 'chosen', 'other', 'fault', 'restored']:
        work = root / 'copies' / lang / key
        dest = logs / lang / key
        dest.mkdir(parents=True)
        (dest / 'manifest').write_text(json.dumps(prepare(lang, key, work), sort_keys=True))
        modes = ['suite', 'regression', 'oracle']
        if lang in ['ts', 'java']:
            modes.insert(0, 'build')
        for mode in modes:
            assert time.monotonic() - start < 495
            command = ['/bin/sh', '-c', script(lang, mode), 'runner', lang, mode]
            before = time.time_ns()
            try:
                run = subprocess.run(command, cwd=work, capture_output=True, timeout=45)
                rc, out, err = run.returncode, run.stdout, run.stderr
            except subprocess.TimeoutExpired as e:
                rc, out, err = 124, e.stdout or b'', e.stderr or b''
            after = time.time_ns()
            (dest / (mode+'.out')).write_bytes(out)
            (dest / (mode+'.err')).write_bytes(err)
            with (logs/'calls').open('a') as f:
                print(json.dumps([lang, key, mode, rc, before, after, command]), file=f)
            hit = marker.encode() in out+err
            print(lang, key, mode, rc, hit, round((after-before)/1e9, 2))
            if rc and (mode == 'build' or rc == 124 or not (hit or (key == 'fault' and mode == 'regression'))):
                print('Stopped', (out+err)[-350:])
                break
