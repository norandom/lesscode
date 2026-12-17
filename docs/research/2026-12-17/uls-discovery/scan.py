from pathlib import Path
import hashlib, json, shutil, subprocess, time

logs = Path('records')
logs.mkdir()
started = time.monotonic()


def run(label, *params):
    assert time.monotonic()-started < 100
    cmd = ['tools/core','deconvolute','leads',str(work),lang,name,*params]
    start = time.time_ns()
    run = subprocess.run(['/usr/bin/timeout','20',*cmd], capture_output=True, env={'PATH':'/absent'})
    end = time.time_ns()
    with (logs/'calls').open('a') as f:
        print(json.dumps([ext,label,start,end,run.returncode,cmd]),file=f)
    (out/(label+'.out')).write_bytes(run.stdout)
    (out/(label+'.err')).write_bytes(run.stderr)
    print(ext,label,run.returncode,run.stderr[:90])
    return run.returncode


for ext,lang,name in [('py','python','want_bytes'),('ts','typescript','rng'),('js','javascript','rng'),
                      ('java','java','read'),('rs','rust','length_bits_count')]:
    out = logs/ext
    out.mkdir()
    frozen = Path('slices/frozen')/ext
    work = Path('work')/ext
    shutil.copytree(frozen/'base',work)
    regression = work/json.loads((frozen/'spec.json').read_text())['regression']
    shutil.copyfile(frozen/'regression',regression)
    if ext in ('py','rs'):
        observer = Path('slices/cases')/ext/'src'/('observe.'+ext)
        (work/'observer').mkdir()
        shutil.copyfile(observer, work/'observer'/observer.name)
    files = {str(f.relative_to(work)):hashlib.sha256(f.read_bytes()).hexdigest()
             for f in work.rglob('*') if f.is_file()}
    manifest = Path('r322/records')/ext/'base/manifest'
    assert files == json.loads(manifest.read_text())
    shutil.copyfile(manifest,out/'manifest')
    if run('first'):
        continue
    reviewed = json.loads((out/'first.out').read_text())['snapshot']
    if run('again', reviewed):
        continue
    original = regression.read_bytes()
    regression.write_bytes(original+b'\n')
    if run('stale', reviewed) != 3:
        continue
    regression.write_bytes(original)
    if run('restored', reviewed):
        continue
    regression.write_bytes(b'function !!! {{{\n')
    if run('broken') != 3:
        continue
    regression.write_bytes(original)
    for i in range(257-len(files)):
        (work/f'padding{i}').touch()
    run('overflow')
