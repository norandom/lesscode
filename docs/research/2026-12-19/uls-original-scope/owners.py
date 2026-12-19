"""Audit 2. Keep the primary results, including the last-name-wins helper error."""
from route import Syntax,methods
from pathlib import Path
import json, hashlib
assert __debug__
out={}
for key,lang,helpers,owner in [('java','java',['remove','isAtFullCapacity'],'class_body'),
                               ('rs','rust',['capacity','set_len','len'],'impl_item')]:
    base=Path('/trial/projects/sources')/key
    d=json.loads((Path('/trial/evidence')/key/'result.json').read_bytes())
    scope=d['scope']
    rows=out[key]={}
    for path in scope['sources']:
        assert hashlib.sha256((base/path).read_bytes()).hexdigest()==d['inputs'][path]
        t=Syntax(base,lang,path)
        if path==scope['provider']:
            method,=[n for n in t.of(*methods) if n.name==d['route']['op'] and n.line==scope['declaration']]
            container=t.enclosing(method,owner)[-1]
        for h in helpers:
            for n in t.of(*methods):
                if n.name!=h:continue
                parents=t.enclosing(n,owner)
                same=path==scope['provider'] and bool(parents) and parents[-1]==container
                rows.setdefault(h,[]).append(dict(file=path,line=n.line,owner_lines=[a.line for a in parents],
                    same_enclosing_body=same,reported=d['helpers'][h]==[path,n.line]))
    for h in helpers:
        assert sum(x['same_enclosing_body'] for x in rows[h])==1
        assert sum(x['reported'] for x in rows[h])==1
print(json.dumps(out,indent=2))
