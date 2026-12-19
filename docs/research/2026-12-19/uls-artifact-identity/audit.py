"""R423 controls plus all mutation byte checks and both added substitutions."""
import os
from pathlib import Path
assert __debug__
previous=Path(__file__).resolve().parent.parent/'uls-runner-adapter'
old=(previous/'audit.py').read_text()
setup=old[old.index('history='):old.index('exec(a)')]
exec(setup)
a=a.replace('len(current)+6==47','len(current)+6==51')
a=a.replace("check_receipt(raw,receipt,arm['receipt_sha256'])","""data=(raw/'receipt.json').read_bytes()
            assert arm['artifact'].encode()==data
            assert arm['receipt_sha256']==sha(data)
            if side!='upstream':
                assert inv['sides'][side]['mutation']==dict(path='/'+side+'/artifact',sha256=sha(data))""")
a=a.replace('exec(s)',"""s=s.replace('==9+extra','==11+extra')
exec(s)""")
exec(a)
for lang in ['js','py']:
    c=calls(home/('new-'+lang)/(lang+'-results'))
    for op in ['guard','record']:
        for msg in ['mutation bytes changed','unselected bytes']:
            assert sum(x[0][2]==op and x[3]==1 and msg in x[4] for x in c)==1
import tarfile
with tarfile.open(previous/'results.tar.xz') as tar:
    paths=sorted(x for x in tar.getnames() if x.endswith('/receipt.json'))
    assert len(paths)==26
    vectors=read(home/'vectors.json')
    assert len(vectors)==26
    for p,(text,h) in zip(paths,vectors):
        raw=tar.extractfile(p).read()
        assert raw==text.encode() and h==sha(raw)
print('26 prior vectors, 26 new receipts, 24 compact mutation pointers, 44 adverse reader decisions verified.')
