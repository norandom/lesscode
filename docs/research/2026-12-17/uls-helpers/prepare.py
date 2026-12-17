from pathlib import Path
import tarfile,os,json,re,hashlib
w=Path(os.environ['W'])
k=Path(os.environ['K'])
src=w/'source/native/src'
kit=w/'kit'
digest=lambda b:hashlib.sha256(b).hexdigest()
def patch(p,a,b):
    s=p.read_text()
    assert s.count(a)==1,a
    p.write_text(s.replace(a,b))
patch(kit/'criterion.py','save(report,dict(output=',"""if os.getenv('TRIAL_CHANGED_HELPER'):
    worker['artifacts']['src/itsdangerous/serializer.py']['provider']['sha256']='0'*64
save(report,dict(output=""")
patch(kit/'publish.py',"branch('incomplete')","""branch('incomplete')
check('substitution',2,TRIAL_CHANGED_HELPER='1')
branch('substituted')""")
patch(kit/'publish.py',"['earlier','incomplete','current']","['earlier','incomplete','substituted','current']")
contracts={}
def collect(plan):
    for path,row in plan.items():
        local=row.get('binding',{}).get('name')
        code=sorted(re.sub(r'\b'+local+r'\b','@local@',v) if local else v for _,v in row['edits'])
        rule={'path':path,'edits':code}
        if rule not in contracts.setdefault(row['role'],[]):contracts[row['role']].append(rule)
with tarfile.open(Path(os.environ['H'])/'records.tar.xz') as t:
    for lang in ['js','ts','py','java','rs']:
        collect(json.load(t.extractfile(f'logs/{lang}/base/plan.out')))
with tarfile.open(Path(os.environ['N'])/'records.tar.xz') as t:
    collect(json.load(t.extractfile('logs/cross/base/plan.out')))
assert len(contracts)==13
py=(w/'slices/frozen/py/base/src/itsdangerous/serializer.py').read_text()
outside=py[:py.index('def load(self, f:')]+py[py.index('\n\n    def loads_unsafe('):]
manifest=dict(templates=contracts,outer=digest(outside.encode()),root=digest((w/'slices/frozen/rs/base/src/lib.rs').read_bytes()),
    providers={n:digest((kit/n).read_bytes()) for n in ('native_events.py','loader.mjs','compiled.py','criterion.py')})
(src/'contracts.json').write_text(json.dumps(manifest,sort_keys=True)+'\n')
p=src/'probe.rs'
patch(p,'        record["pack"]=', '''        record["provider"]=provider(&root,&file,&source,&lang,&role,&record)?;
        record["pack"]=''')
patch(p,'    Ok(json!(results))','''    validate_set(&results)?;
    Ok(json!(results))''')
patch(p,'include!("locals.rs");','''include!("locals.rs");
include!("providers.rs");''')
patch(src/'locals.rs','        _ => return if pinned(role,text)', '''        "bin"|"handler" => return crossing(file,role,all),
        _ => return if pinned(role,text)''')
(src/'providers.rs').write_bytes((k/'providers.rs').read_bytes())
p=src/'step/observation.rs'
patch(p,'            if !self.select_run || w["run"]!=run?', '            if !known_worker(w) || !self.select_run || w["run"]!=run?')
patch(p,'            if !self.select_run || w["run"]!=v["run"]', '            if !known_worker(w) || !self.select_run || w["run"]!=v["run"]')
with p.open('a') as f:f.write((k/'worker.rs').read_text())
