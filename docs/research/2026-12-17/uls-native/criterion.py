from other import *
token=os.environ['ULS_RUN']
report=Path('native-probe.json')
if os.getenv('TRIAL_PRIOR'):
    shutil.copyfile(os.environ['TRIAL_PRIOR'],report)
    sys.exit(0)
out=logs/'publication'/token
out.mkdir()
w=out/'tree'
for folder in ['src','tests']:
    shutil.copytree(folder,w/folder)
roles={'src/itsdangerous/serializer.py':'stream','src/itsdangerous/encoding.py':'encoding','tests/test_cursor.py':'stream-test'}
save(out/'request',{p:['python',role,sha(w/p)] for p,role in roles.items()})
plan=json.loads(subprocess.check_output([core,'deconvolute','probe',str(w),str(out/'request')],timeout=5))
save(out/'plan',plan)
install(w,plan)
cmd=script('py','regression').replace('src:/trial/tools/py','src:/trial/tools/py:/kit').replace('pytest -n','pytest -p native_events --assert=plain -n')
result=subprocess.run(['sh','-c',cmd,'run','py','regression'],cwd=w,timeout=12,capture_output=True,
                      env=dict(os.environ,TRACE=str(out/'events'),ATTEMPT=token))
(out/'pytest').write_bytes(result.stdout+result.stderr)
assert result.returncode==0 and b'1 passed' in result.stdout
events,pid=py_result(out,token,plan)
text=json.dumps(events)+'\n'
worker=dict(run=token,pid=pid,events=text,artifacts=plan,core=sha(Path(core)),adapter=sha(Path(__file__)))
save(report,dict(output=text,worker=worker,exit=0,error=''))
shutil.copyfile(report,out/'report')
shutil.move(str(w),str(root/'work'/token))
