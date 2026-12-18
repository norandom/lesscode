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
for n in [331,332,333,335]:
    for l in ['py','js','ts','java','rs']:
        d=root/str(n)/'logs'/l
        if n==332 and l=='java':
            assert not (d/'history.bundle').exists() and get(d/'derive.out')['gap']=='no terminal read'
            continue
        key='repair' if n==335 else 'goodcheck'
        selection=d/(key+'.expected.json')
        if n==335 and l=='java':
            assert get(selection)['status']=='incomplete'
            continue
        assert get(selection)['status']=='observed'
        cases.append((n,l,d,selection))
assert len(cases)==18
records=[]
for n,l,d,selection in cases:
    wrong=next(p for i,j,_,p in cases if j==l and n!=i)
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
        for control in ['fresh','different','restored','stale']:
            if control=='different':
                state.parent.mkdir(parents=True)
                state.write_bytes(wrong.read_bytes())
            if control=='restored':state.write_bytes(selection.read_bytes())
            if control=='stale':git(repo,'merge','--ff-only','-q','stale')
            rev=git(repo,'rev-parse','HEAD').decode().strip()
            assert rev==(stale if control=='stale' else pub)
            for verb,opts in [('guard',['--branch','main','--revision',rev]),('record',['--declaration',decl])]:
                result=subprocess.run([root/reader,'step',verb,*opts],cwd=repo,capture_output=True,
                    env={'PATH':str(tools),'HOME':str(root),'NO_COLOR':'1'},timeout=5)
                out=(result.stdout+result.stderr).decode().strip()
                expected=3 if reader=='old' and n==335 else int(control!='restored')
                records.append([n,l,reader,control,verb,result.returncode,out])
                (root/'progress.json').write_text(json.dumps(records))
                assert len(records)<=320 and ledger.read_bytes()==original
                assert result.returncode==expected and 'not a step branch' not in out,records[-1]
                if not expected:assert ('accepted' if verb=='guard' else 'recorded already') in out
                if expected==3:assert 'worker' in out and 'unknown field' in out
                if expected==1:
                    fragment={'fresh':'missing selected','different':'differs from the selected','stale':'changed after'}[control]
                    assert fragment in out,records[-1]
        assert not git(repo,'status','--porcelain')
for n in [331,332,333,335]:
    for reader in ['old','new']:
        rows=[r for r in records if r[0]==n and r[2]==reader]
        print(n,reader,len(rows),'commands',sum(r[5]==0 for r in rows),'successes')
(root/'matrix.json').write_text(json.dumps(records,indent=2)+'\n')
