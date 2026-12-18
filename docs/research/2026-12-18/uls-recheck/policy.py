from pathlib import Path
import json,subprocess,sys
root=Path('/trial')
mode=sys.argv[1]
def git(repo,*args):
    return subprocess.check_output(['git',*args],cwd=repo,text=True).strip()
out=[]
for l in ['py','js','ts','rs']:
    repo=root/'clones/339'/l/'new'
    if mode=='changed':
        git(repo,'branch','-m','main','latest')
        git(repo,'switch','-qc','main','latest^')
    rev=git(repo,'rev-parse','main')
    assert rev==git(repo,'rev-parse','latest^')
    ledger=repo/'.kiro/ledger.jsonl'
    before=ledger.read_bytes()
    for verb,args in [('guard',['--branch','main','--revision',rev]),('record',['--declaration','.kiro/specs/trial/step.json'])]:
        result=subprocess.run([root/'new','step',verb,*args],cwd=repo,capture_output=True,timeout=5,
            env={'PATH':'/trial/bin','HOME':'/trial','NO_COLOR':'1'})
        msg=(result.stdout+result.stderr).decode().strip()
        out.append([l,mode,verb,result.returncode,msg])
        (root/(mode+'.json')).write_text(json.dumps(out,indent=2)+'\n')
        assert result.returncode==1 and ('inactive policy' if mode=='changed' else 'No such file') in msg,out[-1]
        assert ledger.read_bytes()==before
    assert not git(repo,'status','--porcelain')
print(mode,len(out),'refusals')
