from pathlib import Path
import os
root=Path(os.environ['W'])
for folder in ['kit','routed']:
 p=root/folder/'observe.py'
 s=p.read_text()
 needle="    code=identify(l,delimit(l,a,check))\n"
 add='''    if l=='java':
        expected=Path('reference.txt').read_text().rstrip('\\n').split('|')[:-1]
        count=[0]
        def compare_before_state(match):
            i=count[0]
            count[0]+=1
            outcome=expected[i].split('/')[0]+'/'
            return ('if(!__uls.substring(__uls.lastIndexOf("|")+1).equals('+
                    json.dumps(outcome)+'))throw new java.lang.AssertionError('+
                    json.dumps('operation outcome differs in case '+str(i))+');'+match.group())
        code,n=re.subn(r'__uls\\+=java\\.lang\\.String\\.valueOf',compare_before_state,code)
        assert n==len(expected)==len(a['cases'])
'''
 assert s.count(needle)==1
 p.write_text(s.replace(needle,needle+add))
