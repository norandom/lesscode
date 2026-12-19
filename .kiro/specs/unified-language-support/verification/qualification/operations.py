"""Measure the actual scope where discovery emits a digest. Keep partial results."""
from pathlib import Path
import json, hashlib, subprocess
assert __debug__
home=Path('/trial')
data=json.loads((home/'distributions.json').read_bytes())
core=home/'final/bin/lesscode-core'
out=home/'operations'
out.mkdir()
results={}
for key,lang in [('js','javascript'),('rs','rust'),('ts','typescript'),('java','java'),('py','python')]:
    here=home/'projects/sources'/key
    entry=data[lang]
    summary=results[lang]={}
    common=['--lang',lang,'--expect-snapshot',entry['snapshot'],'--review-root','.']
    if key=='java' or entry['status']==0:
        file='queue' if key=='java' else key+'-discover'
        d=json.loads((home/'distributions'/(file+'.json')).read_bytes())
        assert d['snapshot']==entry['snapshot']
        summary.update(complete=d['complete'],truncated=d['truncated'],scope=d['scope_sha256'],
            lead_files=len(d['tests']),omitted=len(d['omissions']),sources=len(d['source_files']),
            uses=len(d['bindings']),resolved=sum(b['static_target'] is not None for b in d['bindings']))
    def invoke(cmd,*args):
        p=subprocess.run([core,'deconvolute',cmd,*common,*args],cwd=here,env={'PATH':'/absent'},
            capture_output=True,timeout=240)
        print(lang,cmd,p.returncode,flush=True)
        for k in ['stdout','stderr']:
            (out/(key+'-'+cmd+'.'+k)).write_bytes(getattr(p,k))
        summary[cmd]=dict(status=p.returncode,diagnostic=p.stderr.decode()[:500],
            stdout=hashlib.sha256(p.stdout).hexdigest())
        if p.returncode==0:
            assert json.loads(p.stdout)
    invoke('analyze','--source',entry['source'])
    if summary.get('scope'):
        files=[a for f in d['source_files'] for a in ['--file',f]]
        invoke('measure-scope','--root','.','--expect-scope',summary['scope'],*files)
    invoke('mutate','--source',entry['source'],'--out-dir',out/key)
    summary['mutants']=sum(p.is_file() for p in (out/key).rglob('*'))
    (out/'results.json').write_text(json.dumps(results,indent=2)+'\n')
