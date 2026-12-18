from measure import *
from compare import change,truth
l='java'
d=logs/l
x=read(d/'start.out')
op,test=pair(x)
assert read(d/'derive.out')['gap']=='no terminal read' and not (d/'check').exists()
assert [op,test]==read(oracle(l)/'answer')
for key in ['miss','original-client','fault-client','repair-client']:
    w=arm(l,key)
    if key in ['miss','fault-client']:change(l,w/op)
    if key!='miss':append(w,test,(oracle(l)/'extra').read_text())
    save(d/(key+'.files'),manifest(w))
    failure=int(key=='fault-client')
    data=suite(l,key,w,test,failure)
    if key!='miss':assert ('STATE='+truth[l][failure]).encode() in data
