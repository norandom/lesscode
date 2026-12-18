import hashlib,itertools,json,subprocess
from pathlib import Path
root=Path('/trial')
languages=['py','js','ts','java','rs']
def sha(b):return hashlib.sha256(b).hexdigest()
def get(p):return json.loads(p.read_bytes())
def git(repo,*args):
    return subprocess.check_output(['git',*args],cwd=repo)
def review(n,l):
    d=root/str(n)/'logs'/l
    dst=root/'git'/str(n)/l
    if not (d/'history.bundle').exists():
        assert (n,l)==(332,'java') and get(d/'derive.out')['gap']=='no terminal read'
        assert not (d/'goodcheck.verdict.json').exists()
        return
    dst.parent.mkdir(exist_ok=True,parents=True)
    subprocess.run(['git','clone','-qb','main',d/'history.bundle',dst],check=True)
    doc=get(d/'declaration')
    v=get(d/'goodcheck.verdict.json')
    s=get(d/'goodcheck.expected.json')
    e=get(d/'goodcheck.evidence.json')
    r=get(d/'goodcheck.step-run.json')
    before=get(d/'badcheck.expected.json')
    assert v['result']=='accepted' and s['status']=='observed' and before['status']=='refused'
    assert s['candidate']==v['revision']==e['revision']==git(dst,'rev-parse','HEAD^^').decode().strip()
    assert s['run']==v['run']==e['run'] and s['prior_refusal']==before['run']
    assert v['base']==doc['base']==e['base']
    assert v['hashes']==e['hashes'] and e['provisional']
    for name,pin in [('verdict',s['verdict_sha256']),('evidence',v['observation_sha256'])]:
        b=git(dst,'show','HEAD^:'+doc['outputs'][name])
        assert sha(b)==pin and b==(d/('goodcheck.'+name+'.json')).read_bytes()
    for path,oid in v['hashes']['scope'].items():
        assert git(dst,'rev-parse','HEAD^^:'+path).decode().strip()==oid
    for path,h in r['source_files_sha256'].items():assert sha(git(dst,'show','HEAD^^:'+path))==h
    tests={p:sha(git(dst,'show','HEAD^^:'+p)) for p in doc['test_paths']}
    x=get(d/'start.out')
    assert r['pack_sha256']==x['pack']
    obs=e['criteria'][0]['observation']
    assert len(e['criteria'])==1 and e['criteria'][0]['passed']
    assert obs['actual']==obs['expected']
    assert git(dst,'show','HEAD^^:reference.txt').decode()==obs['expected']
    proposal=d/'derive.out'
    if n>331:
        plan=get(proposal)
        assert get(d/'frozen')['plan']==sha(proposal.read_bytes())
        assert plan['snapshot']==x['snapshot']
        lead,ref=doc['test_paths']
        assert lead in x['leads'] and ref=='reference.txt'
        assert git(dst,'show','HEAD^^:'+lead)==git(dst,'show',doc['base']+':'+lead)+(d/'check').read_bytes()
        assert ('binding' in plan)==(n==333)
    else:assert not proposal.exists()
    assert s['plan_sha256'] is None
    content=dict(snapshot=x['snapshot'],scope=v['hashes']['scope'],source=r['source_files_sha256'],
                 pack=r['pack_sha256'],tests=tests,observation=obs,result=v['result'])
    evidence=dict(study=n,language=l,run=v['run'],base=v['base'],revision=v['revision'],receipt=v['receipt'],
                  plan=sha(proposal.read_bytes()) if proposal.exists() else None,
                  trace=(d/'dispatch.files').exists(),embedded_plan=s['plan_sha256'],
                  timeout=r['counts_by_class'].get('timeout',0),content=content)
    assert evidence['trace']==(n==333)
    for data in [v,s,e,r]:
        if evidence['plan']:assert evidence['plan'] not in json.dumps(data)
    return evidence
def matches(row,plan):
    # No receipt may gain a receiver link merely by finding a later plan.
    return bool(row['embedded_plan'] and plan and row['embedded_plan']==plan)
rows=[]
for l in languages:
    group=[row for n in (331,332,333) if (row:=review(n,l))]
    rows.extend(group)
    for a,b in itertools.combinations(group,2):
        changed=sorted(k for k in a['content'] if a['content'][k]!=b['content'][k])
        print(l,a['study'],b['study'],'changed',changed,'receiver traces',a['trace'],b['trace'])
    for row in group:
        candidates=[None,'0'*64]+[r['plan'] for r in group]
        assert not any(matches(row,p) for p in candidates)
        if row['plan']:
            linked=dict(row,embedded_plan=row['plan'])
            for p in candidates:assert matches(linked,p)==(p==row['plan'])
        if row['timeout']:print(l,row['study'],'accepted with timeouts',row['timeout'])
assert len(rows)==len(set(r['run'] for r in rows))==len(set(r['revision'] for r in rows))==14
print('accepted histories checked',len(rows),'unlinked',sum(r['embedded_plan'] is None for r in rows))
print('same content across different generators',sum(a['content']==b['content'] and a['plan']!=b['plan']
    for a,b in itertools.combinations(rows,2) if a['language']==b['language']))
(root/'comparison.json').write_text(json.dumps(rows,sort_keys=True,indent=2)+'\n')
