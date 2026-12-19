"""Use only the installed executable with an empty tool search path."""
import os, json, subprocess, sys
from pathlib import Path
assert __debug__
home=Path('/trial/final')
core=home/'bin/lesscode-core'
out=Path(sys.argv[1]).absolute()
out.mkdir()
results={}
for lang in ['python','typescript','javascript','java','rust']:
    repo=home/'isolation'/lang/'repo'
    d=json.loads((repo/'oracle.json').read_bytes())
    source=d['source']
    rows={}
    def invoke(command,*args):
        p=subprocess.run([core,'deconvolute',command,*args],cwd=repo,env={'PATH':'/absent','HOME':'/trial'},capture_output=True,timeout=60)
        print(lang,command,p.returncode,file=sys.stderr,flush=True)
        assert p.returncode in (0,1) and p.stdout,p.stderr[-500:]
        record=json.loads(p.stdout)
        (out/(lang+'-'+command+'.json')).write_bytes(p.stdout)
        rows[command]=[p.returncode,record.get('receipt')]
        return record
    snapshot=invoke('inventory','--root','.')['snapshot']
    common=['--lang',lang,'--expect-snapshot',snapshot]
    found=invoke('discover','--reviewed','--root','.','--file',source,'--function',d['provider'],*common)
    assert found['snapshot']==snapshot and not found['truncated']
    common+=['--review-root','.']
    invoke('analyze','--source',source,*common)
    invoke('measure-scope','--root','.','--file',source,*common)
    invoke('mutate','--source',source,'--out-dir',out/lang,*common)
    assert any((out/lang).iterdir())
    results[lang]=rows
print(json.dumps(results,indent=2))
