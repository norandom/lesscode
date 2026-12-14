"""Recompute the breadth, solver replay and fault-score tables from the sealed streams."""
import collections
import csv
import hashlib
import itertools
import json
from pathlib import Path
import random
from statistics import mean, median
import sys

out=Path(sys.argv[1])
summary_dir=Path(sys.argv[2])
summary_dir.mkdir(exist_ok=True)
arms=['uniform','typed','z3','typed-z3','afl','hybrid','guided-afl','guided-hybrid']
scores=json.loads((out/'offline.json').read_bytes())
clean=scores.pop('clean')
assert scores.pop('equivalent')==clean and len(scores)==6
assert all(x.keys()==clean.keys() for x in scores.values())
stream=out/'streams.jsonl'
assert hashlib.sha256(stream.read_bytes()).hexdigest()==(out/'stream.sha256').read_text().strip()
groups=collections.defaultdict(list)
for r in map(json.loads,stream.open()):
    groups[r['n'],r['seed'],r['arm']].append(r)
assert len(groups)==2*20*len(arms)
rows=[]
hits=[]
for n in [3,7]:
    domain={''.join(p)+s for k in range(n) for p in itertools.product('12',repeat=k) for s in '034'}
    domain.update(''.join(p) for p in itertools.product('12',repeat=n))
    canonical={t.ljust(n,'0') for t in domain}
    assert canonical<=clean.keys()
    signatures=[{w for w in canonical if variant[w]!=clean[w]} for variant in scores.values()]
    assert all(signatures) and len({frozenset(s) for s in signatures})==6
    for seed,arm in itertools.product(range(20),arms):
        data=groups[n,seed,arm]
        budget=8 if n==3 else 64
        assert [r['step'] for r in data]==list(range(budget+2))
        assert [r['word'] for r in data[:2]]==['0'*n,'1'*n]
        cells,edges,traces=set(),set(),set()
        witnesses=set()
        parent_selections=0
        for r in data:
            w,t=r['word'],r['trace']
            assert len(w)==n and set(w)<=set('01234') and t in domain and w.startswith(t)
            assert all(e in '12' for e in t[:-1]) and (len(t)==n or t[-1] in '034')
            assert r['record']==clean[w]
            cells.update(enumerate(t))
            edges.update((i,t[i-1] if i else '-',e) for i,e in enumerate(t))
            traces.add(t)
            if r['z3']:
                name=f"{arm}-{n}-{seed}-{r['step']}"
                query=(out/'queries'/f'{name}.smt2').read_text()
                tokens=(out/'queries'/f'{name}.out').read_text().replace('(',' ').replace(')',' ').split()
                assert tokens[0]=='sat' and ''.join(tokens[2::2])==w and '(check-sat)' in query
                i,p,e=r['goal']
                assert int(t[i])==e and (not i or int(t[i-1])==p)
            if r['from_witness']:
                assert r['parent'] in witnesses
                parent_selections+=1
            if r['z3'] and r['admitted']:
                witnesses.add(w)
        found=initial=0
        for fault,variant in scores.items():
            first=next((r for r in data if variant[r['word']]!=clean[r['word']]),None)
            if first:
                found+=1
                initial+=first['step']<2
            hits.append(dict(n=n,seed=seed,arm=arm,fault=fault,step=first['step'] if first else None,
                             micros=first['micros'] if first else None,word=first['word'] if first else None))
        assert sum(r['z3'] for r in data)<=2 and data[-1]['micros']<=30_000_000
        rows.append(dict(n=n,seed=seed,arm=arm,cells=len(cells),edges=len(edges),prefixes=len(traces),
                         full_cells=int(len(cells)==5*n),faults=found,seed_faults=initial,
                         novel_faults=found-initial,duplicates=len(data)-len({r['word'] for r in data}),
                         queries=sum(r['z3'] for r in data),witness_parent_selections=parent_selections,
                         micros=data[-1]['micros']))
def csvfile(name,records):
    with (summary_dir/name).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=records[0],lineterminator="\n");writer.writeheader();writer.writerows(records)
csvfile('seeds.csv',rows)
csvfile('first-hits.csv',hits)
summary=[]
diffs=[]
for n in (3,7):
    per_arm={a:[r for r in rows if r['arm']==a and r['n']==n] for a in arms}
    for a,data in per_arm.items():
        summary.append(dict(n=n,arm=a,cells=median(r['cells'] for r in data),
            all_cells_seeds=sum(r['full_cells'] for r in data),edges=median(r['edges'] for r in data),
            prefixes=median(r['prefixes'] for r in data),mean_faults=mean(r['faults'] for r in data),
            min_faults=min(r['faults'] for r in data),seed_faults=mean(r['seed_faults'] for r in data),
            queries=sum(r['queries'] for r in data),witness_parent_selections=sum(r['witness_parent_selections'] for r in data),
            median_ms=round(median(r['micros'] for r in data)/1000,1)))
    for a,b in [('hybrid','afl'),('guided-hybrid','guided-afl'),('guided-hybrid','hybrid'),
                ('typed-z3','z3'),('hybrid','typed-z3'),('guided-hybrid','uniform')]:
        paired=[(ra['faults']-rb['faults'])*100/6 for ra,rb in zip(per_arm[a],per_arm[b])]
        rng=random.Random(251)
        boot=sorted(sum(rng.choices(paired,k=20))/20 for _ in range(10000))
        diffs.append(dict(n=n,comparison=f'{a} minus {b}',percentage_points=round(mean(paired),2),
                          lower95=round(boot[249],2),upper95=round(boot[9749],2)))
csvfile('summary.csv',summary)
csvfile('paired.csv',diffs)
checks=json.loads((out/'certificates/checks.json').read_bytes())
assert len(checks)==40 and len({(c['seed'],c['claim']) for c in checks})==40
for c in checks:
    traces={r['trace'] for r in groups[7,c['seed'],'guided-hybrid']}
    if c['claim']=='cell':
        assert c['result']=='unsat' and len({(i,e) for t in traces for i,e in enumerate(t)})==35
    else:
        assert c['result']=='sat' and c['trace'] not in traces and c['word'].startswith(c['trace'])
print(f"{len(groups)} complete searches; {sum(map(len,groups.values()))} executions; {len(clean)} offline words per variant.")
print(f"{sum(r['queries'] for r in rows)} search queries replayed; 40 independent coverage checks verified.")
