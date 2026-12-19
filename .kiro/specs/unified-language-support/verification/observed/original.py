"""Reviewed project launcher. Check the original worker's recorded call before reporting."""
import hashlib, json, os, subprocess, sys, tempfile, uuid
from pathlib import Path
language=sys.argv[1]
py=language=='py'
attempt=uuid.uuid4().hex
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
test,source=('tests/test_more.py','more_itertools/more.py') if py else ('test.js','index.js')
with tempfile.TemporaryDirectory() as temp:
    events=Path(temp)/'events'
    env=dict(os.environ,ATTEMPT=attempt,EVENTS=str(events),ALTERNATE='0',PYTHONPATH='/trial/rt/pip:.',PYTHONDONTWRITEBYTECODE='1')
    if py:
        args=['/usr/bin/python3','-m','pytest','-q','-n','2','-p','capture_worker',test+'::test_relative_seek']
    else:
        env['NODE_OPTIONS']='--require='+str(Path('watch.cjs').resolve())
        args=['/trial/rt/node','/trial/node_modules/ava/cli.js','test.js','--match=undefined occupancy']
    p=subprocess.run(args,env=env)
    if 'LESSCODE_EVENTS' not in env:sys.exit(p.returncode)
    rows=[json.loads(line) for line in events.read_text().splitlines()]
    assert all(r['attempt']==attempt for r in rows)
    states=[r for r in rows if r['kind']=='state']
    if py:
        call,=[r for r in rows if r['kind']=='call']
        assert call['source']==[source,sha(source)] and call['test']==[test,sha(test)] and call['argument']==1
        assert call['caller']==5980 and rows[0]['node']==test+'::test_relative_seek' and rows[-1]['kind']=='end'
        assert len({r['pid'] for r in rows})==1
    else:
        loads={r['script']:r for r in rows if r['kind']=='loaded'}
        for row in states:
            assert row['method']=='enqueue' and row['caller']==82
            for key,name in [('script',source),('test',test)]:
                loaded=loads[row[key]]
                assert (loaded['file'],loaded['sha'])==(name,sha(name))
                assert loaded['threadId']==row['threadId'] and loaded['pid']==row['pid']
    report=dict(attempt=env['LESSCODE_ATTEMPT'],worker=attempt,entry='test_relative_seek' if py else 'undefined occupancy',
        test=[test,sha(test)],loaded=[source,sha(source)],provider='relative_seek' if py else 'enqueue',
        input=1 if py else 'undefined',initial='fresh',states=[r['state'] for r in states],exit=p.returncode)
    with open(env['LESSCODE_EVENTS'],'a') as f:print(json.dumps(report),file=f)
    sys.exit(p.returncode)
