from measure import *
from compare import change
l='java'
d=logs/l
op,test=pair(read(d/'start.out'))
state=read(d/'frozen')['value']
w=arm(l,'reverse-fault')
change(l,w/op)
shutil.copyfile(d/'reverse.test',w/test)
append(w,test,checked(read(d/'reverse.out'),state))
save(d/'reverse-fault.files',manifest(w))
s=suite(l,'reverse-fault',w,test,1)
assert terminal(s)!=state and terminal(s)==terminal((d/'fault.out').read_bytes()+(d/'fault.err').read_bytes())
