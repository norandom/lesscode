"""Close the observed guard input gaps and replay source-derived guard predictions."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

t=Path('/trial/transfer')
out=Path('/trial/results/guard')
out.mkdir(exist_ok=True)
def dump(name,obj):
    (out/name).write_text(json.dumps(obj,indent=2))
def tool(*args,**kw):
    return subprocess.run(args,cwd=t,check=True,**kw)
def cell(event):
    return {'0':(0,True),'1':(0,False),'2':(1,True),'3':(2,True),
            '5':(1,False),'6':(2,False)}[event]
encode={cell(k):k for k in '012356'}
rows=[r for r in map(json.loads,Path('/trial/results/streams.jsonl').open())
      if (r['n'],r['seed'],r['arm'])==(7,0,'guided-hybrid')]
seen={cell(e) for r in rows for e in r['trace'] if e!='4'}
initial=set(seen)
tool('rustc','--edition','2021','probe.rs','-o','probe')
with (out/'probe.log').open('w') as log:
    tool('./probe',stdout=log)
for p in t.glob('*.smt2'):
    (out/p.name).write_bytes(p.read_bytes())
header=(t/'same.smt2').read_text().split('(assert (distinct base clean))')[0]
witnesses=[]
while True:
    cells=' '.join(f'(and (= stop {s}) (= ok {str(v).lower()}))' for s,v in sorted(seen))
    query=header+f'(assert (not (or {cells})))\n(check-sat)\n'
    path=out/f'gap-{len(witnesses)}.smt2'
    path.write_text(query)
    def solve():
        return subprocess.check_output(['/trial/z3/usr/bin/z3','-T:5',path],text=True).strip()
    answer=solve()
    if answer=='unsat':
        path.with_suffix('.out').write_text(answer+'\n')
        break
    assert answer=='sat'
    path.write_text(query+'(get-value (stop ok))\n')
    raw=solve()
    path.with_suffix('.out').write_text(raw+'\n')
    match=re.fullmatch(r'sat\s+\(\(stop (\d)\)\s+\(ok (true|false)\)\)',raw)
    assert match
    c=(int(match[1]),match[2]=='true')
    assert c not in seen
    seen.add(c)
    witnesses.append(encode[c])
assert len(seen)==6 and set(witnesses)=={'5','6'}
words={r['word'] for r in rows}
# Prefixes force observable retries and keep the original limit of seven calls.
for symbol in [encode[c] for c in sorted(initial)] + witnesses:
    for depth in range(7):
        words.add(('1'*depth+symbol).ljust(7,'0'))
route_witness=out/'route-witness.txt'
if route_witness.exists():
    words.add(route_witness.read_text().strip())
words=sorted(words)
cases=t/'cases.json'
cases.write_text(json.dumps([dict(id=w,replies=list(map(int,w))) for w in words]))
# Use the same frozen dependencies/binaries for both checkouts. Rebuild only changed sources.
src=t.parent/'src'
adapter=Path('tools/guide-optimizer/src/adapter.rs')
changed=['model/src/repair.rs','model/src/check.rs','model/src/measure.rs',str(adapter)]
harness=(t/'harness.rs').read_text().replace('authoring.repairs = REPAIRS;', 'authoring.repairs = case["replies"].as_array().unwrap().len()-1;')
harness=harness.replace('2 => Stop::CutOff','2 | 5 => Stop::CutOff').replace('3 => Stop::Refused','3 | 6 => Stop::Refused').replace('if code == 1 {','if matches!(code, 1 | 5 | 6) {')
original={p:(src/p).read_bytes() for p in changed}
values={}
try:
    for label,revision in [('baseline','214c2a1'),('candidate','48010b5'),('adverse','48010b5')]:
        for p in changed:
            (src/p).write_bytes((t/revision/p).read_bytes())
        text=(src/adapter).read_text().rstrip()
        assert text.endswith('}')
        if label=='adverse':
            line='                Stop::Refused => failed("the request was refused".into()),\n'
            assert text.count(line)==1
            text=text.replace(line,'')
        (src/adapter).write_text(text[:-1]+harness+'\n}\n')
        with (out/f'{label}.log').open('w') as log:
            tool('cargo','nextest','run','--locked','--manifest-path',str(src/'tools/guide-optimizer/Cargo.toml'),
                 '--run-ignored','only','-E','test(=adapter::trials::histories_through_the_adapter)',
                 env={**os.environ,'HISTORY_IN':str(cases),'HISTORY_OUT':str(t/'reports.json')},
                 stdout=log,stderr=subprocess.STDOUT)
        values[label]={r['id']:r['value'] for r in json.loads((t/'reports.json').read_bytes())['reports']}
        assert set(values[label])==set(words)
finally:
    for p,data in original.items():
        (src/p).write_bytes(data)
assert values['baseline']==values['candidate']
assert all(hashlib.sha256(json.dumps(values['candidate'][r['word']],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()==r['record'] for r in rows)
diffs=[w for w in words if values['candidate'][w]!=values['adverse'][w]]
missed=[]
admission_diffs=[]
for w in words:
    good, bad = values['candidate'][w], values['adverse'][w]
    trace=w[:len(good['attempts'])]
    admission_changed = good['admitted'] != bad['admitted']
    if admission_changed:
        admission_diffs.append(w)
    assert admission_changed == ('3' in trace)
    if (w in diffs) != admission_changed:
        missed.append(dict(word=w,trace=trace,changed_fields=sorted(k for k in good if good[k]!=bad[k])))
for k in '012356':
    attempt=values['candidate'][k+'0'*6]['attempts'][0]
    assert attempt['admitted']==(k=='0')
    assert attempt['stop_reason']=={'0':'complete','1':'complete','2':'cut_off','3':'refusal','5':'cut_off','6':'refusal'}[k]
assert values['adverse']['3'+'0'*6]['attempts'][0]['admitted']
dump('records.json',values)
dump('summary.json',dict(original_cells=sorted(initial),solver_additions=witnesses,cells_after=sorted(seen),
                        replayed_per_arm=len(words),clean_differences=0,adverse_differences=len(diffs), admission_differences=len(admission_diffs),
                        additional_record_differences=missed,
                        retained_seed_words=len(set(r['word'] for r in rows))))
