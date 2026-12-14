"""Ask Z3 to challenge two precise coverage claims; replay every SAT result."""
from collections import defaultdict
import json
from pathlib import Path
import socket
import subprocess

out=Path('/trial/results')
cert=out/'certificates'
cert.mkdir()
groups=defaultdict(set)
for line in (out/'streams.jsonl').open():
    r=json.loads(line)
    if r['arm']=='guided-hybrid' and r['n']==7:
        groups[r['seed']].add(r['trace'])
sock=socket.socket(socket.AF_UNIX)
sock.connect('/trial/adapter.sock')
reader=sock.makefile('rb')
checks=[]
for seed, traces in sorted(groups.items()):
    n=7
    model=['(set-option :timeout 5000)','(set-logic QF_LIA)']
    for i in range(n):
        live='true' if i==0 else f'(and live{i-1} (or (= e{i-1} 1) (= e{i-1} 2)))'
        model.extend([f'(declare-const e{i} Int)',f'(assert (and (<= 0 e{i}) (<= e{i} 4)))',
                      f'(define-fun live{i} () Bool {live})'])
    seen=[{t[i] for t in traces if len(t)>i} for i in range(n)]
    missing='(or '+' '.join(f'(and live{i} (not (or '+ ' '.join(f'(= e{i} {v})' for v in sorted(s))+')))' for i,s in enumerate(seen))+')'
    terms=[f'(* {6**(n-i-1)} (ite live{i} (+ e{i} 1) 0))' for i in range(n)]
    model.append('(define-fun prefix () Int (+ '+' '.join(terms)+'))')
    keys=sorted(sum((int(v)+1)*6**(n-i-1) for i,v in enumerate(t)) for t in traces)
    absent='(distinct prefix '+' '.join(map(str,keys))+')'
    for label,goal in [('cell',missing),('prefix',absent)]:
        path=cert/f'{seed}-{label}.smt2'
        query='\n'.join(model+[f'(assert {goal})','(check-sat)'])+'\n'
        path.write_text(query)
        def run():
            return subprocess.check_output(['/trial/z3/usr/bin/z3','-T:5',path],text=True,timeout=6)
        answer=run().strip()
        witness=None
        trace=None
        if answer=='sat':
            path.write_text(query+'(get-value ('+' '.join(f'e{i}' for i in range(n))+'))\n')
            raw=run()
            tokens=raw.translate(str.maketrans({'(':' ',')':' '})).split()
            assert tokens[0]=='sat' and tokens[1::2]==[f'e{i}' for i in range(n)]
            witness=''.join(tokens[2::2])
            sock.sendall(witness.encode()+b'\n')
            record=json.loads(reader.readline())
            trace=witness[:len(record['attempts'])]
            actual=[a['stop_reason'] for a in record['attempts']]
            assert actual==[{'0':'complete','1':'complete','2':'cut_off','3':'refusal','4':'error'}[e] for e in trace]
            assert all(a['admitted']==(e=='0') for a,e in zip(record['attempts'],trace))
            assert all(e in '12' for e in trace[:-1]) and (len(trace)==n or trace[-1] in '034')
            assert (trace not in traces if label=='prefix' else any(e not in seen[i] for i,e in enumerate(trace)))
        else:
            assert answer=='unsat'
            raw=answer+'\n'
        path.with_suffix('.out').write_text(raw)
        checks.append(dict(seed=seed,claim=label,result=answer,word=witness,trace=trace))
sock.sendall(b'end\n')
(cert/'checks.json').write_text(json.dumps(checks,indent=2))
