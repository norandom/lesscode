from common import *
assert (logs/'py/base-suite.err').read_text().endswith('No module named pytest\n')
assert (root/'tools/py/pytest').exists()
s=Path('/kit/compare.py').read_text()
s=s.replace("w=arm(l,key)","w=root/'work'/l/key if key=='base' else arm(l,key)")
s=s.replace("before=scan(l,key+'-selection',w)","before=read(d/'base-selection.out') if key=='base' else scan(l,key+'-selection',w)")
s=s.replace("result(l,key+'-suite',w,test)","result(l,'fixed-suite' if key=='base' else key+'-suite',w,test)")
exec(compile(s,'compare-with-python-path','exec'))
