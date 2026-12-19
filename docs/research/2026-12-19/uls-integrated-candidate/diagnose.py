"""Two apparatus corrections. Inspect the original 100 calls. Do not execute a project."""
import os,subprocess
from pathlib import Path
assert __debug__
kit=Path('/kit')
records=Path('records')
# The analyzer refuses to score an import-only bin. Require that exact refusal,
# including the specific missing edge when the receiver is absent.
s=(kit/'audit.py').read_text()
assert s.count('    assert rc in (0,1)')==1
s=s.replace('    assert rc in (0,1)',"""    if key not in ('caller','both'):
        assert checked(analysis,3)==''
        why=':2: unresolved side-effect dependency ../uuid-bin.js' if key=='missing' else ': no executable body beyond imports'
        assert (out/(analysis+'.err')).read_text().strip()==f'error: {binfile}: {binfile}'+why
        assert binfile+why in files[binfile]['modules']['gaps']
        return data['snapshot']
    assert rc==1 and json.loads((out/(analysis+'.out')).read_bytes())['gaps']==[
        {'reason':'dynamic code execution','location':binfile+':3'}]""")
exec(compile(s,'diagnostic-audit','exec'),{})
# R410 saves CLI stdout with the .out suffix. Give the unchanged pinned join
# the exact saved bytes under its expected filenames.
for f in [*records.glob('*/inventory.out'),records/'restored/updated.out']:
    dst=f.with_suffix('')
    assert not dst.exists()
    os.link(f,dst)
    assert os.path.samefile(f,dst)
subprocess.run(['python3','-B','/kit/join.py'],stdout=open('diagnostic-join.json','xb'),check=True)
