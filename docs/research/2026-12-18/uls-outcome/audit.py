from pathlib import Path
import json,hashlib,tarfile
root=Path(__file__).parent
p=root/'native'
def get(name):return json.loads((p/name).read_bytes())
def classes(name):
 r=get(name);m={x['number']:x for x in r['mutants']};return r['counts_by_class'],m
old=get('native-result.json');new=get('native-result2.json')
assert old['returncode']==2 and new['returncode']==0 and old['checkout_equal'] and new['checkout_equal']
assert old['seconds']<480 and new['seconds']<480
for name in ['first-base-run.json','first-step-run.json']:
 c,m=classes(name);assert c.get('timeout')==2 and [m[i]['class'] for i in [10,11]]==['timeout','timeout']
for name in ['historical-base-run.json','base-run.json','step-run.json']:
 c,m=classes(name);assert c.get('timeout',0)==0 and c['killed']==12 and c['survived']==2
 assert [m[i]['class'] for i in [10,11]]==['killed','killed']
 if name=='step-run.json':
  assert [m[i]['sha256'] for i in [10,11]]==['5ac9f991be3c1ad18fb1b9cca420222c97208ac69fc17c2ae7fa8ccaa856e404','5b10702c74655693aa8b020e129be2e5038158a8234c57fec89c56737b2e157c']
pub=get('publish.json');assert [x['returncode'] for x in pub if 'returncode' in x]==[0,0,1,1]
assert [x[1] for x in get('stale.json')]==[1,1]
assert [x[1] for x in get('policy.json')]==[1,1]
readers=get('readers.json');assert [x[2] for x in readers]==[0,0,0,0] and readers[0][2:]==readers[2][2:] and readers[1][2:]==readers[3][2:]
stall=get('stall.json');assert stall['returncode']==124 and not stall['confirmed_difference'] and not stall['state_complete']
archive=(p/'archive-audit.txt').read_text();assert 'commands 50' in archive and '21 checkout comparisons 56 tagged calls' in archive
assert hashlib.sha256(Path.home().joinpath('.cache/lesscode/uls-native-outcome-263-evidence/core').read_bytes()).hexdigest()==(p/'core.sha256').read_text().split()[0]
print('first native check incomplete; corrected native check accepted')
print('three native mutation runs killed exact Java sites 10 and 11; original timeout receipts retained')
print('record and guard accepted locally; fresh, stale and changed policy refused')
print('older and newer readers agreed; no-difference stall remained incomplete')
print('archived four-language and crossing audit matched')
