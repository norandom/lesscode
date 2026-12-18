from pathlib import Path
from copy import deepcopy
import hashlib,json

root=Path('/home/mc/Source/lesscode/docs/research/2026-12-18')
out=Path('/home/mc/.cache/lesscode/uls-python-evidence-join-291')
artifacts={
 'base':('uls-native-python-edge-2/baseline.json','uls-python-runtime-witness/witness-base.json','uls-python-runtime-witness/base.log'),
 'direct':('uls-python-dynamic-alias/direct_member_rebind.json','uls-python-runtime-witness/witness-direct.json','uls-python-runtime-witness/direct.log'),
 'setattr':('uls-python-dynamic-alias/setattr_member_rebind.json','uls-python-runtime-witness/witness-setattr.json','uls-python-runtime-witness/setattr.log'),
}
def read(name):return json.loads((root/name).read_text())
def digest(name):return hashlib.sha256((root/name).read_bytes()).hexdigest()
def produce():
    attempts={}
    for key,(native_file,worker_file,log_file) in artifacts.items():
        native=read(native_file);worker=read(worker_file);log=(root/log_file).read_text()
        assert native['complete'] is False and native['review_required'] is True
        seed=native['seed'];source=Path(worker['source']).relative_to(worker['root']).as_posix()
        test=Path(worker['test']).relative_to(worker['root']).as_posix()
        files=native['inventory']['files']
        assert source==seed['file'] and files[source]['sha256']==worker['source_sha256']
        assert files[test]['sha256']==worker['test_sha256']
        proposals=native['leads']['receiver_tests']
        assert proposals and all(p['file']==test and p['spelling'].endswith('.'+seed['spelling']) for p in proposals)
        wanted=source.removesuffix('.py').replace('/','.')+'.'+seed['owner']
        calls=worker['calls']
        assert all(c['code_file']==worker['source'] and c['code_first_line']==seed['line'] and c['receiver_type']==wanted for c in calls)
        if '1 passed' in log:result='passed'
        elif '1 failed' in log:result='failed'
        else:raise ValueError('unknown test result')
        assert (len(calls)==len(proposals))== (result=='passed')
        open_=['native-incomplete','observer-scope-incomplete']
        if result!='passed':open_+=['test-failed','binding-not-observed']
        attempts[key]={'native_artifact':native_file,'native_sha256':digest(native_file),
                       'worker_artifact':worker_file,'worker_sha256':digest(worker_file),
                       'test_log':log_file,'test_log_sha256':digest(log_file),
                       'snapshot':native['snapshot'],'source':{'path':source,'sha256':worker['source_sha256']},
                       'test':{'path':test,'sha256':worker['test_sha256']},
                       'seed':seed,'static_proposals':proposals,'executed_calls':calls,
                       'test_result':result,'status':'partial','open':open_}
    return {'schema':'uls-shared-v2','language':'python','status':'partial','attempts':attempts}
def validate(value):
    if value!=produce():raise ValueError('does not match native/worker artifacts')
    return 'partial'
record=produce();assert validate(record)=='partial'
(out/'record.json').write_text(json.dumps(record,indent=2)+'\n')
controls={}
def control(name,attempt,mutate):
    changed=deepcopy(record);mutate(changed['attempts'][attempt])
    try:validate(changed)
    except ValueError:controls[name]='refused'
    else:controls[name]='accepted-incorrectly'
    assert controls[name]=='refused'
control('false-complete','base',lambda x:x.update(status='complete',open=[]))
control('worker-source-hash','base',lambda x:x['source'].update(sha256='0'*64))
control('worker-test-hash','direct',lambda x:x['test'].update(sha256='0'*64))
control('fabricated-executed-call','direct',lambda x:x['executed_calls'].append(deepcopy(record['attempts']['base']['executed_calls'][0])))
control('erase-missing-binding','setattr',lambda x:x['open'].remove('binding-not-observed'))
(out/'controls.json').write_text(json.dumps(controls,indent=2)+'\n')
print(json.dumps({'status':record['status'],'attempts':{k:{'static':len(x['static_proposals']),'executed':len(x['executed_calls']),'result':x['test_result'],'open':x['open']} for k,x in record['attempts'].items()},'controls':controls},indent=2))
