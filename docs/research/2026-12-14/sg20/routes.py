"""Refine SG2's Boolean result to the rejection route on two concrete payloads."""
import json
from pathlib import Path
import re
import subprocess
import sys

out=Path(sys.argv[2]) if len(sys.argv)>2 else Path('/trial/results/guard')
prelude=(out/'same.smt2').read_text().split('(assert (distinct base clean))')[0]
tags={}
for label in ['base','clean','fault']:
    term=re.search(rf'^\(define-fun {label} \(\) Bool (.*)\)$',prelude,re.M)[1]
    guard_ids=[]
    while m:=re.fullmatch(r'\(and \(distinct stop ([12])\) (.*)\)',term):
        guard_ids.append(int(m[1]))
        term=m[2]
    assert term=='ok' and len(set(guard_ids))==len(guard_ids)
    tags[label]=guard_ids
    routed='(ite ok 0 1)'
    for stop in reversed(guard_ids):
        routed=f'(ite (= stop {stop}) {stop+1} {routed})'
    prelude+=f'(define-fun {label}Route () Int {routed})\n'
def solve(name,body):
    p=out/(name+'.smt2')
    p.write_text(prelude+body+'\n')
    raw=subprocess.check_output(['/trial/z3/usr/bin/z3','-T:5',p],text=True,timeout=6)
    p.with_suffix('.out').write_text(raw)
    return raw.strip()
def token(stop,ok):
    return {('0','true'):'0',('0','false'):'1',('1','true'):'2',('1','false'):'5',
            ('2','true'):'3',('2','false'):'6'}[stop,ok]
if sys.argv[1]=='ask':
    assert solve('route-clean','(assert (distinct baseRoute cleanRoute))(check-sat)')=='unsat'
    raw=solve('route-only-witness','(assert (and (= clean fault) (distinct cleanRoute faultRoute)))'
              '(check-sat)(get-value (stop ok))')
    m=re.fullmatch(r'sat\s+\(\(stop (\d)\)\s+\(ok (true|false)\)\)',raw)
    assert m
    w=token(m[1],m[2])+'0'*6
    (out/'route-witness.txt').write_text(w+'\n')
    table={}
    for s in '012':
        for ok in ['true','false']:
            raw=solve(f'route-cell-{s}-{ok}',f'(assert (= stop {s}))(assert (= ok {ok}))'
                      '(check-sat)(get-value (baseRoute cleanRoute faultRoute))')
            vals=list(map(int,re.findall(r'(?:base|clean|fault)Route (\d)',raw)))
            assert len(vals)==3
            table[token(s,ok)]=vals
    (out/'routes.json').write_text(json.dumps(table,indent=2))
else:
    data=json.loads((out/'records.json').read_bytes())
    table=json.loads((out/'routes.json').read_bytes())
    w=(out/'route-witness.txt').read_text().strip()
    assert data['candidate'][w]['admitted']==data['adverse'][w]['admitted']
    assert data['candidate'][w]['feedback']!=data['adverse'][w]['feedback']
    # Read exact feedback from independent complete-payload controls for the judge.
    reject=data['baseline']['1000000']['attempts'][0]['feedback']
    reasons=[[],reject,['the reply was cut off before the pack was complete'],['the request was refused']]
    classified={}
    for i,arm in enumerate(['baseline','candidate','adverse']):
        classified[arm]={}
        for word,r in data[arm].items():
            routes=[]
            for e,a in zip(word,r['attempts']):
                if e=='4':
                    assert a['stop_reason']=='error'
                    routes.append(4)
                else:
                    route=reasons.index(a['feedback'])
                    assert a['admitted']==(route==0) and route==table[e][i]
                    routes.append(route)
            classified[arm][word]=routes
    predicted={w for w in data['candidate'] if classified['candidate'][w]!=classified['adverse'][w]}
    observed={w for w in data['candidate'] if data['candidate'][w]!=data['adverse'][w]}
    assert classified['baseline']==classified['candidate'] and predicted==observed
    result=dict(words=len(data['baseline']),witness=w,full_record_differences=len(observed),exact_agreement=True)
    receipt=out/'route-audit.json'
    if receipt.exists():
        assert json.loads(receipt.read_bytes())==result
    else:
        receipt.write_text(json.dumps(result,indent=2))
    print(f"Guard replay: {len(data['baseline'])} words per version, {len(observed)} adverse record differences.")
