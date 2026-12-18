from common import *
import re
def commands(l,test):
    cmd=lambda key:['/bin/sh','/kit/runner.sh',l,key,test]
    return (cmd('build') if l in ('ts','java') else None),cmd('tests')
def pair(x):
    assert x['status']=='candidate' and len(x['leads'])==1 and not x['complete']
    return x['declarations'][0][0],x['leads'][0]
def terminal(data):
    value,=re.findall(rb'AMP>([^\r\n]*?)<END',data)
    assert 0<len(value)<4096
    return value.decode()
def checked(plan,state):
    marker='#VERIFY' if '#VERIFY' in plan['code'] else '//VERIFY'
    assert plan['code'].count(marker)==1 and plan['check'].count('EXPECTED')==1
    code=plan['code']
    if '//OUTCOME_CHECK_0' in code:
        outcomes=state.split('|')[:-1]
        assert len(outcomes)==len(plan['cases'])
        for i,item in enumerate(outcomes):
            value=item.split('/')[0]+'/'
            check=('if(!__uls.substring(__uls.lastIndexOf("|")+1).equals('+
                   json.dumps(value)+'))throw new java.lang.AssertionError('+
                   json.dumps('operation outcome differs in case '+str(i))+');')
            mark='//OUTCOME_CHECK_'+str(i)
            assert code.count(mark)==1
            code=code.replace(mark,check)
    return code.replace(marker,plan['check'].replace('EXPECTED',json.dumps(state,ensure_ascii=False)))
def suite(l,key,w,test,expect=0):
    build,cmd=commands(l,test)
    for name,args,rc in [(key+'-build',build,0),(key,cmd,expect)]:
        if not args:continue
        p=run(l,name,w,args,**({'PYTHONPATH':'/trial/tools/py'} if l=='py' else {}))
        data=p.stdout+p.stderr
        assert p.returncode==rc,(key,rc,data[:300],data[-400:])
    return data
def append(w,test,code):
    with (w/test).open('ab') as f:f.write(code.encode())
