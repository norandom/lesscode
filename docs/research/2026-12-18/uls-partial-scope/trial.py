from pathlib import Path
from hashlib import sha256
from copy import deepcopy
import json

root=Path('/home/mc/Source/lesscode/docs/research/2026-12-18')
out=Path('/home/mc/.cache/lesscode/uls-partial-scope-284')
artifacts=['uls-binding-full/py-leads.json','uls-binding-full/js-leads.json',
           'uls-alternatives/ts-leads.json','uls-java-component/leads.json',
           'uls-binding-full/rs-leads.json']
def source(path):
    data=(root/path).read_bytes()
    outer=json.loads(data)
    return outer.get('output',outer),sha256(data).hexdigest()
def produce():
    rows={}
    for path in artifacts:
        raw,artifact_hash=source(path)
        lang=raw['lang']
        assert lang not in rows and raw['snapshot'] and raw['complete'] is False
        files=raw['files']
        candidates=[]
        for name,span,digest in raw['declarations']:
            assert files[name]==digest and len(span)==4
            candidates.append({'path':name,'span':span,'sha256':digest})
        tests=[]
        for name in raw['leads']:
            assert name in files and name in raw['tests']
            tests.append({'path':name,'sha256':files[name]})
        open_=['native-incomplete','roles-unreviewed','binding-unverified','effects-unobserved']
        if len(candidates)!=1: open_.append('declarations-'+('missing' if not candidates else 'ambiguous'))
        if len(tests)!=1: open_.append('test-leads-'+('missing' if not tests else 'ambiguous'))
        if raw['gaps']:open_.append('native-parser-gaps')
        rows[lang]={'artifact':path,'artifact_sha256':artifact_hash,
                    'snapshot':raw['snapshot'],'native_status':raw['status'],
                    'native_complete':raw['complete'],'native_file_count':len(files),
                    'candidates':candidates,'test_leads':tests,
                    'native_tests':raw['tests'],'native_gaps':raw['gaps'],
                    'provisional_pair':{'source':candidates[0], 'test':tests[0]} if len(candidates)==len(tests)==1 else None,
                    'status':'partial','open':open_}
    return {'schema':'uls-scope-proto-v1','status':'partial','components':rows}
def validate(record):
    if record != produce():raise ValueError('record differs from native receipts')
    return 'partial'
record=produce()
assert validate(record)=='partial'
(out/'record.json').write_text(json.dumps(record,indent=2)+'\n')
controls={}
def control(name,lang,change):
    altered=deepcopy(record)
    change(altered['components'][lang])
    try:validate(altered)
    except ValueError:controls[name]='refused'
    else:controls[name]='accepted-incorrectly'
    assert controls[name]=='refused'
control('false-complete','python',lambda r:r.update(status='complete',open=[]))
control('erase-typescript-alternative','typescript',lambda r:r['candidates'].pop())
control('erase-java-gap','java',lambda r:r['native_gaps'].pop())
control('change-javascript-source','javascript',lambda r:r['candidates'][0].update(sha256='0'*64))
control('fabricate-java-test','java',lambda r:r['test_leads'].append({'path':'org/apache/commons/collections4/queue/CircularFifoQueueTest.java','sha256':'0'*64}))
(out/'controls.json').write_text(json.dumps(controls,indent=2)+'\n')
print(json.dumps({'status':record['status'],'components':{k:{'candidates':len(v['candidates']),'test_leads':len(v['test_leads']),'open':v['open']} for k,v in record['components'].items()},'controls':controls},indent=2))
