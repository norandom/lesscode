from pathlib import Path
from hashlib import sha256
from copy import deepcopy
import json

research=Path('/home/mc/Source/lesscode/docs/research/2026-12-18')
out=Path('/home/mc/.cache/lesscode/uls-js-evidence-join-296')
source_artifacts={
 'base':'uls-js-undefined-regression/base-events.jsonl',
 'mutant':'uls-js-undefined-regression/mutant-events.jsonl',
}
def digest(data):return sha256(data).hexdigest()
def read(path):return (research/path).read_bytes()
def events(path):return [json.loads(x) for x in read(path).splitlines()]
def produce():
    native=json.loads((out/'current.json').read_text())
    assert native['complete'] is False and native['lang']=='javascript'
    assert len(native['declarations'])==len(native['leads'])==1
    source,span,source_hash=native['declarations'][0]
    test=native['leads'][0]
    assert native['files'][source]==source_hash and native['files'][test]
    inputs=json.loads(read('uls-js-undefined-regression/inputs.json'))
    archived=json.loads(read('uls-js-undefined-regression/summary.json'))
    assert inputs['base'][source]==source_hash and inputs['base'][test]==native['files'][test]
    assert inputs['mutant'][test]==native['files'][test]
    assert inputs['base'][source]!=inputs['mutant'][source]
    assert '7 tests passed' in read('uls-js-undefined-regression/base.log').decode()
    import gzip
    assert '1 test failed' in gzip.decompress(read('uls-js-undefined-regression/mutant.log.gz')).decode()
    sides={}
    for side,artifact in source_artifacts.items():
        rows=events(artifact)
        parsed=[r for r in rows if r['kind']=='parsed']
        assert len(parsed)==1 and parsed[0]['sha256']==inputs[side][source]
        state=[r for r in rows if r['kind']=='state']
        assert state and all(r['pid']==parsed[0]['pid'] and r['scriptId']==parsed[0]['scriptId'] and r['state'] for r in state)
        calls=[]
        for r in state:
            if r['lineNumber']==span[0]:calls.append([])
            assert calls
            calls[-1].append(r)
        undefined=[c for c in calls if c[0]['state']['inputType']=='undefined']
        assert len(undefined)==1
        states=[{'line':r['lineNumber'],'head':r['state']['head'],'tail':r['state']['tail'],'size':r['state']['size']} for r in undefined[0]]
        assert states==archived[side]['undefined_states']
        sides[side]={'source':{'path':source,'sha256':inputs[side][source]},
                     'test':{'path':test,'sha256':inputs[side][test]},
                     'event_artifact':artifact,'event_sha256':digest(read(artifact)),
                     'worker_pid':parsed[0]['pid'],'script_id':parsed[0]['scriptId'],
                     'observed_calls':len(calls),'undefined_states':states,
                     'test_result':archived[side]['test_result']}
    open_=['native-incomplete','binding-unverified','current-attempt-unbound',
           'mutant-native-unreviewed','effect-order-incomplete']
    return {'schema':'uls-shared-v2','language':'javascript','status':'partial',
            'native_snapshot':native['snapshot'],'native_output_sha256':digest((out/'current.json').read_bytes()),
            'declarations':native['declarations'],'test_leads':native['leads'],
            'native_gaps':native['gaps'],'sides':sides,'open':open_}
def validate(value):
    if value!=produce():raise ValueError('record differs from pinned inputs')
    return 'partial'
record=produce();assert validate(record)=='partial'
(out/'record.json').write_text(json.dumps(record,indent=2)+'\n')
controls={}
def control(name,change):
    x=deepcopy(record);change(x)
    try:validate(x)
    except ValueError:controls[name]='refused'
    else:controls[name]='accepted-incorrectly'
    assert controls[name]=='refused'
control('false-complete',lambda x:x.update(status='complete',open=[]))
control('changed-test-digest',lambda x:x['sides']['base']['test'].update(sha256='0'*64))
control('changed-mutant-source',lambda x:x['sides']['mutant']['source'].update(sha256='0'*64))
control('erased-mutant-effect',lambda x:x['sides']['mutant']['undefined_states'].pop())
control('mixed-source-test',lambda x:x['sides']['base']['test'].update(sha256='6ef1d97191d2faf3e7cf8f54bbe935d665c0d2f7dd0a21d0fc7fb2278ed4f5b6'))
(out/'controls.json').write_text(json.dumps(controls,indent=2)+'\n')
print(json.dumps({'status':record['status'],'snapshot':record['native_snapshot'],'sides':{k:{'calls':v['observed_calls'],'input_states':v['undefined_states'],'test_result':v['test_result']} for k,v in record['sides'].items()},'open':open_,'controls':controls},indent=2))
