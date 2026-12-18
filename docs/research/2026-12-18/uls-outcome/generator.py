from pathlib import Path
import os
w=Path(os.environ['W']);p=w/'source/native/src/inventory.rs'
t=p.read_text();old='for (setup,call,n) in cases{';assert t.count(old)==1
t=t.replace(old,'for (case_index,(setup,call,n)) in cases.iter().enumerate(){')
old='text+=&format!("__uls+=java.lang.String.valueOf({read})+\\"|\\";\\n");'
assert t.count(old)==1
t=t.replace(old,'text+=&format!("//OUTCOME_CHECK_{case_index}\\n");\n                    '+old)
p.write_text(t)
p=w/'routed/measure.py';t=p.read_text();needle='    return plan[\'code\'].replace(marker,plan[\'check\'].replace(\'EXPECTED\',json.dumps(state,ensure_ascii=False)))'
assert t.count(needle)==1
replacement='''    code=plan['code']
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
    return code.replace(marker,plan['check'].replace('EXPECTED',json.dumps(state,ensure_ascii=False)))'''
t=t.replace(needle,replacement)
p.write_text(t)
