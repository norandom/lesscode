from pathlib import Path
import json,shutil,subprocess
root=Path('/trial');base=root/'v3';cases=root/'v3-cases-committed';cases.mkdir(exist_ok=True)
results={}
for case in ('record-clean','guard-clean','changed-evidence','missing-evidence','changed-verdict','changed-source'):
 repo=cases/case
 shutil.copytree(base,repo,symlinks=True)
 spec=json.loads((repo/'.kiro/specs/trial/step.json').read_text())
 evidence=repo/'.kiro/specs/trial/evidence.json';verdict=repo/'.kiro/specs/trial/verdict.json'
 if case=='changed-evidence':evidence.write_bytes(evidence.read_bytes()+b'\n')
 elif case=='missing-evidence':evidence.unlink()
 elif case=='changed-verdict':verdict.write_bytes(verdict.read_bytes()+b'\n')
 elif case=='changed-source':
  p=repo/spec['scope'][0];p.write_bytes(p.read_bytes()+b'\n')
 if not case.endswith('clean'):
  subprocess.run(['git','-C',str(repo),'add','-A'],check=True)
  subprocess.run(['git','-C',str(repo),'-c','user.name=Trial','-c','user.email=trial@example.org',
                  'commit','-qm',case],check=True)
 action='record' if case=='record-clean' else 'guard'
 args=['step',action,'--repo',str(repo)]
 args+=['--declaration','.kiro/specs/trial/step.json'] if action=='record' else ['--branch','main','--revision','HEAD']
 row={}
 for binary in ('legacy','core'):
  p=subprocess.run([str(root/'tools'/binary),*args],capture_output=True,text=True)
  row[binary]={'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr}
 results[case]=row
 print(case,row,flush=True)
 assert row['legacy']['exit']==row['core']['exit'],case
 assert row['core']['exit']==(0 if case.endswith('clean') else 1),case
(root/'v3-matrix.json').write_text(json.dumps(results,indent=2)+'\n')
