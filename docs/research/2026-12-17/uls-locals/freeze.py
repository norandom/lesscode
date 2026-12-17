# Pin the auxiliary worker and test sources reviewed in R328.
from pathlib import Path
import os,json,tarfile,hashlib
w=Path(os.environ['W'])
def hash_of(s): return hashlib.sha256(s.encode()).hexdigest()
pins={}
with tarfile.open(Path(os.environ['N'])/'records.tar.xz') as t:
    for lang in ['js','ts','py','java','rs']:
        plans=json.load(t.extractfile(f'logs/{lang}/base/plan.out'))
        for p,row in plans.items():
            if row['role'] not in ['bytes','stream','reader','bits']:
                pins.setdefault(row['role'],set()).add(row['before'])
for lang,path,start,end,role in [('py','src/itsdangerous/serializer.py','def loads(\n','\n\n    def load(','loads'),
                                ('rs','src/bits.rs','fn push_number_checked(', '\n    }','checked')]:
    source=(w/'slices/frozen'/lang/'base'/path).read_text()
    i=source.rindex(start)
    j=source.index(end,i)+(len(end) if lang=='rs' else 0)
    pins[role]={hash_of(source[i:j])}
(w/'source/native/src/pins.json').write_text(json.dumps({k:sorted(v) for k,v in pins.items()},sort_keys=True)+'\n')
