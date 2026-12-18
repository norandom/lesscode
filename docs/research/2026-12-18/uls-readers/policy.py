from pathlib import Path
import json,subprocess,sys
root=Path('/trial')
mode=sys.argv[1]
def git(repo,*args):
    return subprocess.check_output(['git',*args],cwd=repo,text=True).strip()
out=[]
for n in [339,341]:
  for reader in ['old','new']:
    for l in ['py','js','ts','rs']:
        repo=root/'clones'/str(n)/l/reader
        if mode=='changed':
            git(repo,'branch','-m','main','latest')
            git(repo,'switch','-qc','main','latest^')
        rev=git(repo,'rev-parse','main')
        assert rev==git(repo,'rev-parse','latest^')
        ledger=repo/'.kiro/ledger.jsonl'
        before=ledger.read_bytes()
        for verb,args in [('guard',['--branch','main','--revision',rev]),('record',['--declaration','.kiro/specs/trial/step.json'])]:
            result=subprocess.run([root/reader,'step',verb,*args],cwd=repo,capture_output=True,timeout=5,
                env={'PATH':'/trial/bin','HOME':'/trial','NO_COLOR':'1'})
            msg=(result.stdout+result.stderr).decode().strip()
            out.append([n,reader,l,mode,verb,result.returncode,msg])
            (root/(mode+'.json')).write_text(json.dumps(out,indent=2)+'\n')
            assert result.returncode==1 and ('inactive policy' if mode=='changed' else ('No such file' if reader=='old' else 'missing active review')) in msg,out[-1]
            if reader=='new':assert 'run step check' in msg
            assert ledger.read_bytes()==before
        assert not git(repo,'status','--porcelain')
assert len(out)==32
print(mode,len(out),'refusals')
