from controls import *
from controls import dispatch
import controls
def verify_java(data,plan,marker):
    events=re.findall('SITE_(?:IN|OUT)_[0-9]+|'+re.escape(marker),data.decode())
    # One original test runs before or after the generated test. The
    # collection constructor invokes add for each of its three inputs.
    expected=[]
    for i,(_,_,n) in enumerate(plan['cases']):
        expected+=[marker]*3+['SITE_IN_'+str(i)]+[marker]*n+['SITE_OUT_'+str(i)]
    assert events in ([marker]*4+expected,expected+[marker]*4),events
if __name__=='__main__':
    assert not (root/'oracle').exists()
    d=logs/'java'
    a=read(d/'derive.out')
    x=read(d/'start.out')
    data=lambda k:(d/(k+'.out')).read_bytes()+(d/(k+'.err')).read_bytes()
    state=terminal(data('one'))
    assert state==terminal(data('two'))==terminal(data('dispatch'))
    assert b'AssertionError' in (root/'freeze.log').read_bytes()
    verify_java(data('dispatch'),a,x['entry']['marker'])
    controls.check_intervals=verify_java
    b=read(d/'reverse.out')
    w=arm('java','reversed')
    op,test=pair(x)
    shutil.copyfile(d/'reverse.test',w/test)
    append(w,test,checked(b,state))
    assert terminal(suite('java','reversed',w,test))==state
    dispatch('java','reverse-trace',x,b,state,d/'reverse.test')
    extra=checked(a,state)
    assert len(extra.encode())<=32768 and len(a['cases'])<=8
    (d/'check').write_text(extra)
    save(d/'frozen',dict(value=state,source=x['snapshot'],check=sha(d/'check'),plan=sha(d/'derive.out')))
