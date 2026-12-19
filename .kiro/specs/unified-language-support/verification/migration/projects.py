"""Read the pinned upstream inventories with the candidate's reviewed CLI."""
from pathlib import Path
import subprocess, json, os, sys
assert __debug__
out=Path(sys.argv[1]).absolute()
out.mkdir()
results={}
for root,lang,source,op in [
    ('ts','typescript','src/lib/Queue.ts','dequeue'),
    ('js','javascript','index.js','enqueue'),
    ('rs','rust','src/array_string.rs','try_push_str'),
    ('java','java','main/org/apache/commons/collections4/queue/CircularFifoQueue.java','add'),
    ('py','python','more_itertools/more.py','relative_seek')]:
    here=Path('/trial/projects/sources')/root
    def run(name,*args):
        p=subprocess.run(['/trial/final/bin/lesscode-core','deconvolute',name,'--root','.',*args],
            cwd=here,env={'PATH':'/absent'},capture_output=True,timeout=240)
        print(lang,name,p.returncode,file=sys.stderr,flush=True)
        (out/(root+'-'+name+'.json')).write_bytes(p.stdout)
        (out/(root+'-'+name+'.err')).write_bytes(p.stderr)
        return p
    inventory=json.loads(run('inventory').stdout)
    selection=run('discover','--reviewed','--lang',lang,'--file',source,'--function',op,
        '--expect-snapshot',inventory['snapshot'])
    summary=dict(snapshot=inventory['snapshot'],files=len(inventory['files']),source=source,function=op,
        status=selection.returncode,diagnostic=selection.stderr.decode()[:500])
    if selection.stdout:
        data=json.loads(selection.stdout)
        assert data['snapshot']==inventory['snapshot']
        summary.update(truncated=data['truncated'],scope=data.get('scope_sha256'),test_gap=data.get('test_gap'),
            sources=len(data.get('source_files') or []))
    results[lang]=summary
print(json.dumps(results,indent=2))
