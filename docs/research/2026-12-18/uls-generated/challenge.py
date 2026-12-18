from measure import *
from compare import change,truth
import traceback
def challenge(l):
    d=logs/l
    x=read(d/'start.out')
    op,test=pair(x)
    assert [op,test]==read(oracle(l)/'answer')
    f=read(d/'frozen')
    assert f['check']==sha(d/'check') and f['source']==x['snapshot']
    assert f['plan']==sha(d/'derive.out')
    failure=100 if l=='rs' else 1
    for key in ['miss','base','equal','fault','repair','original-client','fault-client','rename']:
        w=arm(l,key)
        assert manifest(w)==x['files']
        if key in ['miss','fault','fault-client']:change(l,w/op)
        if key=='equal':append(w,op,'\n')
        if key.endswith('client'):append(w,test,(oracle(l)/'extra').read_text())
        elif key=='rename':
            shutil.copyfile(d/'renamed-test',w/test)
            append(w,test,checked(read(d/'renamed.out'),f['value']))
        elif key!='miss':append(w,test,(d/'check').read_text())
        save(d/(key+'.files'),manifest(w))
        bad=key in ['fault','fault-client']
        data=suite(l,key,w,test,failure if bad else 0)
        if key.endswith('client'):
            assert ('STATE='+truth[l][int(bad)]).encode() in data
        elif key!='miss':
            # A failure traceback may quote the print statement as source.
            value,=re.findall(rb'^AMP>(.*?)<END\r?$',data,re.M)
            assert (value.decode()!=f['value'])==bad
            print(l,key,value.decode(),flush=True)
    save(d/'eligible',f['check'])
for l in sys.argv[1:]:
    try:challenge(l)
    except Exception:traceback.print_exc()
