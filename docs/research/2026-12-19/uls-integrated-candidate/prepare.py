"""Port R410's inputs to production commands, preserving every behavioral assertion."""
from pathlib import Path
import sys
kit=Path(sys.argv[1])
def change(name,*pairs):
    f=kit/(name+'.py')
    s=f.read_text()
    for before,after in pairs:
        assert s.count(before)==1,before
        s=s.replace(before,after)
    f.write_text(s)
change('cross',
 ("'review-javascript'","'inventory'"),
 ("binfile], (0,1,3),\n        PATH='/absent', TRIAL_ROOT=str(path), TRIAL_SNAPSHOT=stamp)",
  "binfile,'--review-root','.','--expect-snapshot',stamp], (0,1,3), PATH='/absent')"),
 ("for key in ['base','caller','callee','both','restored','missing']:",
 """from review import seal,verify
arms=['base','caller','callee','both','restored','missing']
for key in arms:"""),
 ("        stamp = review('inventory')","""    except ValueError:
        raise
seal(arms)
for key in arms:
    path=root/'arms'/key
    out=records/key
    try:
        verify(key,path)
        stamp = review('inventory')"""))
change('narrow',("incomplete JavaScript review","supply --review-root and --expect-snapshot from inventory"))
f=kit/'audit.py'
s=f.read_text()
start=s.index("    tree =")
end=s.index("    return data['snapshot']")
f.write_text(s[:start]+"""    files=data['files']
    assert {p:f['sha256'] for p,f in files.items()}==manifest
    assert files[binfile]['language']=='javascript'
    assert files['src/uuid-bin.ts']['language']=='typescript'
    assert 'generated candidate' in files[binfile]['roles']
    edge,=files[binfile]['modules']['dependencies']
    assert edge['request']=='../uuid-bin.js'
    assert edge['target']==(None if key=='missing' else handler)
    rc=events[(key,analysis)]
    assert rc in (0,1)
    report=json.loads(checked(analysis,rc))
    assert report['lang']=='javascript' and report['source']==binfile
    assert report['receipt']=='deconvolution-analysis-v2'
    assert bool(rc)==bool(report['gaps'])
"""+s[end:].replace('stale JavaScript review','stale inventory snapshot')
.replace("assert snapshots['base'] == snapshots['restored']","assert hashes['base']==hashes['restored']")
.replace("len(set(snapshots.values())) == 5","len(set(snapshots.values())) == 6"))
