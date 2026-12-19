"""Count the cumulative candidate, all changed native callers and this trial's kit."""
from pathlib import Path
import subprocess, difflib, os, json
kit=Path(__file__).resolve().parent
scratch=Path(os.environ['V'])
revision='88d7c099'
tracked=set(subprocess.check_output(['git','ls-tree','-r','--name-only',revision,'native/src','native/tests','native/complexity-budgets.json'],text=True).splitlines())
paths=tracked|{str(p.relative_to(scratch)) for folder in ['native/src','native/tests'] for p in (scratch/folder).rglob('*') if p.is_file()}
files=[]
added=removed=0
for name in sorted(paths):
    before=subprocess.check_output(['git','show',revision+':'+name]) if name in tracked else b''
    after=(scratch/name).read_bytes() if (scratch/name).is_file() else b''
    if before==after:continue
    files.append(name)
    if name.endswith(('.rs','budgets.json')):
        a,b=before.splitlines(),after.splitlines()
        same=sum(m.size for m in difflib.SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks())
        print(name,len(b)-same,same-len(a))
        added+=len(b)-same
        removed+=len(a)-same
    else:print(name,len(after)-len(before),'fixture bytes')
kit_lines=sum(len(f.read_bytes().splitlines()) for f in kit.iterdir() if f.suffix in ('.sh','.py','.rs'))
print('native and budget',added,-removed,'kit',kit_lines,'gross',added+kit_lines,'net',added+kit_lines-removed)
(scratch/'delta.txt').write_text(''.join(f+'\n' for f in files))
assert added+kit_lines<=2500
