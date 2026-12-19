"""Independent arm extraction. The comparator never receives arm identities."""
from pathlib import Path
import subprocess
import json

rows=[]
labels=[]
def pair(label,a,b,c,provider='known'):
    fields=['|'.join(t) for t in (a,b,c)]
    assert not any('\t' in t for t in fields)
    rows.append('\t'.join(fields+[provider]))
    labels.append(label)

def extract(tag,arm,start,mode):
    d=Path('results')/f'{tag}-{arm}-{mode}-sample'
    assert (d/'status').read_text()=='0\n'
    return (d/'out').read_text().splitlines()[start:start+3]

for tag,offset,edit in [('py',3,'fault'),('ts',4,'fault'),('js',4,'fault'),
                        ('java',1,'fault'),('java',7,'line'),('rs',3,'fault')]:
    a=extract(tag,'base',offset,'arms')
    assert a==extract(tag,'base',offset,'trace')
    key=tag+'-'+edit
    for arm in ['base','equivalent','restored',edit]:
        b=extract(tag,arm,offset,'arms')
        c=extract(tag,arm,offset,'trace')
        pair((key,arm),a,b,c)
    pair((key,'lost'),a,a[:2],a[:2])
    wrong=[a[0],a[2],a[1]]
    pair((key,'reordered'),a,wrong,wrong)
    pair((key,'unresolved'),a,a,a,'unknown')
    pair((key,'partial_difference'),a,b,c,'unknown')
    pair((key,'substituted'),a,b,a)

assert len(rows)==len(labels)==54
payload='\n'.join(rows)+'\n'
output=subprocess.check_output(['./compare'],input=payload,text=True)
Path('input.tsv').write_text(payload)
Path('output.tsv').write_text(output)
answers=dict(zip(labels,output.splitlines(),strict=True))
Path('report.json').write_text(json.dumps([[*k, v] for k,v in answers.items()],indent=2))
for (group,label),answer in answers.items():
    expected={'lost':'incomplete\torder','reordered':'incomplete\torder',
              'unresolved':'incomplete\tunresolved','substituted':'incomplete\tmismatch',
              'partial_difference':'state_difference\tunresolved',
              'line':'state_difference\tclear','fault':'state_difference\tclear'}.get(label,'equal\tclear')
    assert answer==expected,(group,label,answer)
print('six populations, 54 outcomes verified')
