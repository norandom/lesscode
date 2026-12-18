from pathlib import Path
import subprocess,json,hashlib,os
root=Path('/trial')
decl='.kiro/specs/trial/step.json'
def sha(b):return hashlib.sha256(b).hexdigest()
def get(path):return json.loads(path.read_bytes())
def git(repo,*args):return subprocess.check_output(['git',*args],cwd=repo)
tools=root/'bin'
tools.mkdir()
(tools/'git').symlink_to('/usr/bin/git')
cases=[]
for n in [331,332,333,335,337,339,341]:
    for l in ['py','js','ts','java','rs']:
        d=root/str(n)/'logs'/l
        if n==332 and l=='java':
            assert not (d/'history.bundle').exists() and get(d/'derive.out')['gap']=='no terminal read'
            continue
        key='repair' if n>=335 else 'goodcheck'
        selection=d/(key+'.expected.json')
        if n>=335 and l=='java':
            assert get(selection)['status']=='incomplete'
            continue
        assert get(selection)['status']=='observed'
        cases.append((n,l,d,selection))
assert len(cases)==30
records=[]
for n,l,d,selection in cases:
    wrong=next(p for i,j,_,p in cases if j==l and n!=i)
    refusal='repair-parent.expected.json' if n==341 else 'fault.expected.json'
    if n>=339:
        assert get(d/'repair.verdict.json')['repair']==get(d/refusal)['handoff']
    for reader in ['old','new']:
        repo=root/'clones'/str(n)/l/reader
        repo.parent.mkdir(parents=True,exist_ok=True)
        subprocess.run(['git','clone','-qb','main',d/'history.bundle',repo],check=True)
        stale=git(repo,'rev-parse','HEAD').decode().strip()
        pub=git(repo,'rev-parse','HEAD^').decode().strip()
        assert git(repo,'rev-parse','HEAD^^').decode().strip()==get(selection)['candidate']
        git(repo,'switch','-q','-c','publication',pub)
        git(repo,'branch','-m','main','stale')
        git(repo,'branch','-m','publication','main')
        state=repo/'.git/lesscode/observations'/sha(decl.encode())/'expected.json'
        assert not state.exists()
        ledger=repo/'.kiro/ledger.jsonl'
        original=ledger.read_bytes()
        assert len(original.splitlines())==1 and json.loads(original)['verdict_sha256']==get(selection)['verdict_sha256']
        controls=['fresh','different','restored','stale']
        if n>=337:
            controls[1:1]=['no-selection','no-fault','changed-fault']
            orig=(d/refusal).read_bytes()
            fault=state.parent/(json.loads(orig)['run']+'.json')
        state.parent.mkdir(parents=True)
        for control in controls:
            if control=='no-selection':fault.write_bytes(orig)
            if control=='no-fault':
                fault.unlink()
                state.write_bytes(selection.read_bytes())
            if control=='changed-fault':
                changed=json.loads(orig)
                changed['handoff']['actual']=changed['handoff']['expected']
                fault.write_text(json.dumps(changed))
            if n>=337 and control=='different':fault.write_bytes(orig)
            if control=='different':
                state.write_bytes(wrong.read_bytes())
            if control=='restored':state.write_bytes(selection.read_bytes())
            if control=='stale':git(repo,'merge','--ff-only','-q','stale')
            rev=git(repo,'rev-parse','HEAD').decode().strip()
            assert rev==(stale if control=='stale' else pub)
            for verb,opts in [('guard',['--branch','main','--revision',rev]),('record',['--declaration',decl])]:
                result=subprocess.run([root/reader,'step',verb,*opts],cwd=repo,capture_output=True,
                    env={'PATH':str(tools),'HOME':str(root),'NO_COLOR':'1'},timeout=5)
                out=(result.stdout+result.stderr).decode().strip()
                expected=int(control!='restored')
                records.append([n,l,reader,control,verb,result.returncode,out])
                (root/'progress.json').write_text(json.dumps(records))
                assert len(records)<=630 and ledger.read_bytes()==original
                assert result.returncode==expected and 'not a step branch' not in out,records[-1]
                if not expected:assert ('accepted' if verb=='guard' else 'recorded already') in out
                if expected==1:
                    fragment={'fresh':'missing counterexample' if n>=337 else 'missing selected',
                              'no-selection':'missing selected','no-fault':'missing counterexample',
                              'changed-fault':'counterexample changed','different':'differs from the selected','stale':'changed after'}[control]
                    assert fragment in out,records[-1]
        assert not git(repo,'status','--porcelain')
for n in [331,332,333,335,337,339,341]:
    for reader in ['old','new']:
        rows=[r for r in records if r[0]==n and r[2]==reader]
        print(n,reader,len(rows),'commands',sum(r[5]==0 for r in rows),'successes')
assert len(records)==624
legacy=lambda name:[(n,l,c,v,rc,s) for n,l,i,c,v,rc,s in records if n<341 and i==name]
assert legacy('old')==legacy('new')
assert [r[:2]+r[3:] for r in records if r[2]=='old']==[r[:2]+r[3:] for r in records if r[2]=='new']
prior=get(root/'previous.json')
assert legacy('old')==[(n,l,c,v,rc,s) for n,l,i,c,v,rc,s in prior if i=='new']
assert sum(r[5]==0 for r in records)==120
(root/'matrix.json').write_text(json.dumps(records,indent=2)+'\n')
