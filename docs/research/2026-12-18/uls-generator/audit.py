from pathlib import Path
import json,hashlib,subprocess
root=Path(__file__).parent
load=lambda name:json.loads((root/name).read_bytes())
plans=load('generator-results.json');assert set(plans)=={'py','js','ts','java','rs'}
assert all(plans[k]['unchanged'] for k in ['py','js','ts','rs'])
assert plans['java']['cases']==4 and not plans['java']['unchanged']
plan=load('generator-plan.json');assert len(plan['cases'])==4 and all(plan['code'].count('//OUTCOME_CHECK_'+str(i))==1 for i in range(4))
mutants=load('generator-mutants.json');assert [m['exit'] for m in mutants]==[0,1,1]
assert [m['early'] for m in mutants]==[False,True,True]
assert [m['sha256'] for m in mutants[1:]]==['5ac9f991be3c1ad18fb1b9cca420222c97208ac69fc17c2ae7fa8ccaa856e404','5b10702c74655693aa8b020e129be2e5038158a8234c57fec89c56737b2e157c']
result=load('native-result3.json');assert result['returncode']==0 and result['checkout_equal'] and result['seconds']<480
for name in ['historical-base-run.json','base-run.json','step-run.json']:
 d=load(name);assert d['counts_by_class']=={'killed':12,'survived':2}
 m={x['number']:x for x in d['mutants']};assert [m[i]['class'] for i in [10,11]]==['killed','killed']
 if name=='step-run.json':assert [m[i]['sha256'] for i in [10,11]]==[x['sha256'] for x in mutants[1:]]
publication=load('publish3.json');assert [r['returncode'] for r in publication if 'returncode' in r]==[0,0,1,1]
readers=load('readers3.json');assert [r[2] for r in readers]==[0,0,0,0] and readers[0][2:]==readers[2][2:] and readers[1][2:]==readers[3][2:]
assert [r[1] for r in load('stale3.json')]==[1,1]
assert [r[1] for r in load('policy3.json')]==[1,1]
assert hashlib.sha256(Path.home().joinpath('.cache/lesscode/uls-generator-264-evidence/core').read_bytes()).hexdigest()==(root/'core.sha256').read_text().split()[0]
print('five generated plans verified, Java early checks and exact mutations verified')
print('generated native check accepted with complete checkout preservation')
print('local publication, readers, fresh, stale and policy controls verified')
