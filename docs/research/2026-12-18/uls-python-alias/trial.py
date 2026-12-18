from pathlib import Path
from hashlib import sha256
import ast, json, shutil

base=Path('/home/mc/.cache/lesscode/uls-python-alias-286')
original=base/'more-itertools-10.5.0'
seed='relative_seek'

def text_hash(path):
    return sha256(path.read_bytes()).hexdigest()

def analyze(root):
    package=root/'more_itertools'
    sources={p.stem:(p,ast.parse(p.read_text())) for p in package.glob('*.py')}
    found=[]
    for module,(path,tree) in sources.items():
        for cls in (n for n in tree.body if isinstance(n,ast.ClassDef)):
            for method in (n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name==seed):
                found.append((module,cls.name,path,method.lineno))
    assert len(found)==1,found
    module,cls,path,line=found[0]
    init=sources['__init__'][1]
    exported=any(isinstance(n,ast.ImportFrom) and n.module==module and n.level==1 and any(x.name=='*' for x in n.names) for n in init.body)
    calls=[]
    test_hashes={}
    for test in sorted((root/'tests').rglob('*.py')):
        tree=ast.parse(test.read_text())
        test_hashes[test.relative_to(root).as_posix()]=text_hash(test)
        aliases={a.asname or a.name for n in tree.body if isinstance(n,ast.Import) for a in n.names if a.name=='more_itertools'}
        for owner in (n for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test_')):
            local={}
            active=set(aliases)
            for stmt in owner.body:
                if isinstance(stmt,(ast.Assign,ast.AnnAssign)):
                    targets=stmt.targets if isinstance(stmt,ast.Assign) else [stmt.target]
                    value=stmt.value
                    for target in targets:
                        if not isinstance(target,ast.Name):continue
                        name=target.id
                        if name in active:active.remove(name)
                        valid=(isinstance(value,ast.Call) and isinstance(value.func,ast.Attribute)
                               and isinstance(value.func.value,ast.Name) and value.func.value.id in active
                               and value.func.attr==cls and exported)
                        local[name]=cls if valid else None
                for call in (n for n in ast.walk(stmt) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr==seed):
                    receiver=call.func.value
                    name=receiver.id if isinstance(receiver,ast.Name) else None
                    status='bound' if name is not None and local.get(name)==cls else 'open'
                    calls.append({'test':test.relative_to(root).as_posix(),'owner':owner.name,'line':call.lineno,'receiver':name,'status':status,'gap':None if status=='bound' else 'receiver-or-export-unverified'})
    return {'source':path.relative_to(root).as_posix(),'source_sha256':text_hash(path),
            'export_sha256':text_hash(package/'__init__.py'),'class':cls,'method':seed,'definition_line':line,
            'exported':exported,'test_hashes':test_hashes,'calls':calls}

results={'baseline':analyze(original)}
assert len(results['baseline']['calls'])==5 and all(c['status']=='bound' for c in results['baseline']['calls'])
variants={
 'other_constructor':('tests/test_more.py','s = mi.seekable(iterable)','s = mi.peekable(iterable)'),
 'receiver_reassigned':('tests/test_more.py','s.relative_seek(2)','s = object()\n        s.relative_seek(2)'),
 'import_shadowed':('tests/test_more.py','s = mi.seekable(iterable)','mi = object()\n        s = mi.seekable(iterable)'),
 'export_removed':('more_itertools/__init__.py','from .more import *  # noqa',''),
}
for name,(relative,old,new) in variants.items():
    dest=base/name
    shutil.copytree(original,dest)
    p=dest/relative
    data=p.read_text()
    if name in ('other_constructor','import_shadowed'):
        # Only the actual test method: change its final occurrence.
        at=data.index('    def test_relative_seek(self):')
        prefix,body=data[:at],data[at:]
        assert old in body
        body=body.replace(old,new,1)
        data=prefix+body
    else:
        assert old in data
        data=data.replace(old,new,1)
    p.write_text(data)
    results[name]=analyze(dest)
    assert len(results[name]['calls'])==5 and all(c['status']=='open' and c['gap'] for c in results[name]['calls']),name
(base/'results.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps({name:{'calls':len(row['calls']),'bound':sum(c['status']=='bound' for c in row['calls']),'open':sum(c['status']=='open' for c in row['calls'])} for name,row in results.items()},indent=2))
