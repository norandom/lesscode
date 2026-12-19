"""One reviewed test location in each immutable archive. No project execution."""
from dataclasses import dataclass
from pathlib import Path
import json, subprocess, re, posixpath, tomllib

def require(condition,reason):
    if not condition: raise ValueError(reason)

def run(args,cwd):
    return subprocess.run(args,cwd=cwd,timeout=240,capture_output=True,env={'PATH':'/absent'})

@dataclass
class Node:
    kind:str
    a:int
    b:int
    line:int
    name:str
    def owns(self,n):
        return self.a<=n.a and n.b<=self.b

class Syntax:
    def __init__(self,root,lang,path):
        self.data=(root/path).read_bytes()
        p=run(['/trial/inspect',lang,path],root)
        require(not p.returncode,p.stderr.decode()[-256:])
        self.nodes=[]
        for row in p.stdout.decode().splitlines():
            _,kind,start,end,line,col,name=row.split('\t',6)
            self.nodes.append(Node(kind,int(start),int(end),int(line),name))
    def text(self,node):
        return self.data[node.a:node.b].decode()
    def of(self,*kinds):
        return [n for n in self.nodes if n.kind in kinds]
    def enclosing(self,n,*kinds):
        return [p for p in self.of(*kinds) if p.owns(n)]
    def identifiers(self,n):
        return [self.text(x) for x in self.nodes if n.owns(x) and x.kind.endswith('identifier')]

def unique(items,what):
    require(len(items)==1,f'{what}: {len(items)} candidates')
    return items[0]

methods=['function_definition','function_item','method_definition','method_declaration']
classes=['class_definition','class_declaration','impl_item']
def route(root,lang,path,line):
    tree=Syntax(root,lang,path)
    calls=tree.of('call_expression','call','method_invocation')
    possible=[n for n in calls if n.line==line and re.match(r'^\w+\.\w+\(',tree.text(n))]
    loc=unique([n for n in possible if not any(n.owns(x) and n!=x for x in possible)],'test call')
    obj,op=tree.text(loc).split('(')[0].split('.')
    frames=tree.enclosing(loc,*methods,'arrow_function','function_expression')
    require(frames,'no enclosing test')
    scope=frames[0] if lang=='typescript' else frames[-1]
    assignments=[]
    for n in tree.of('assignment','assignment_expression','variable_declarator','let_declaration'):
        if not scope.owns(n) or n.a>=loc.a:continue
        m=re.fullmatch(r'(?:let mut )?'+re.escape(obj)+r'\s*=\s*(.+?);?',tree.text(n),re.S)
        if m:assignments.append((n,m[1]))
    assign,rhs=unique(assignments,'reaching assignment')
    if lang=='typescript':
        hook=tree.enclosing(assign,'call_expression')
        require(any(tree.text(n).startswith('beforeEach(') for n in hook),'unverified setup')
    choices=re.findall(r'(?:new\s+)?([A-Za-z_]\w*(?:\.\w+)*)(?:::[<]\d+>::new)?\s*(?:<>)?\(',rhs)
    if len(choices)>1:
        return {'gap':'competing constructors','alternatives':choices,'line':assign.line,'file':path}
    constructor=unique(choices,'constructor')
    require(re.fullmatch(r'(?:new )?[\w.]+(?:::\<\d+\>::new|<>|)?\([^()]*\)',rhs) is not None,'indirect assignment')
    return dict(test=path,call=line,receiver=obj,op=op,constructor=constructor,assignment=assign.line,
                caller=frames[-1].name or frames[-1].line,rhs=rhs)

def resolve(root,lang,r):
    test=r['test']
    unit=Syntax(root,lang,test)
    constructor=r['constructor']
    owner=constructor.split('.')[-1]
    seen={}
    edges=[]
    external=set()
    tests=set([test])
    def add(f):
        require((root/f).is_file() and '..' not in Path(f).parts,'missing local source '+f)
        if f not in seen:
            require(len(seen)<256,'file limit')
            seen[f]=Syntax(root,lang,f)
        return seen[f]
    def link(orig,dest):
        edges.append([orig,dest])
        require(len(edges)<=4096,'reference limit')
        return add(dest)
    def imports(t):
        return [t.text(n) for n in t.of('import_statement','import_from_statement','import_declaration','use_declaration','export_statement')]
    if lang=='python':
        alias=constructor.split('.')[0]
        package=unique([s.split()[1] for s in imports(unit) if s.endswith(' as '+alias)],'package')
        init=package+'/__init__.py'
        names=[]
        for line in imports(link(test,init)):
            m=re.fullmatch(r'from \.(\w+) import \*',line)
            require(m,'unsupported package export')
            module=package+'/'+m[1]+'.py'
            t=link(init,module)
            names.extend([module for n in t.of('class_definition') if n.name==owner])
        provider=unique(names,'exported class')
        require(any(owner in re.findall(r"['\x22](\w+)['\x22]",seen[provider].text(n)) for n in seen[provider].of('assignment')
                    if seen[provider].text(n).startswith('__all__')),'class not exported')
        for f,t in list(seen.items()):
            for line in imports(t):
                if line.startswith('from .'):
                    module=line.split()[1]
                    require(module.startswith('.') and not module.startswith('..'),'nonlocal import')
                    link(f,package+'/'+module[1:]+'.py')
    elif lang in ('javascript','typescript'):
        ts=lang=='typescript'
        pkg=json.loads((root/'package.json').read_bytes())
        if ts:
            config=json.loads((root/'tsconfig.json').read_bytes())['compilerOptions']
            require(config['module']=='commonjs' and not set(config).intersection(['paths','baseUrl','rootDirs','moduleResolution']),'module options')
        else:require(pkg.get('type')=='module','module mode')
        def ref(origin,spec):
            if not spec.startswith('.'):
                require(any(spec in pkg.get(k,{}) for k in ('dependencies','devDependencies')),'undeclared dependency '+spec)
                external.add(spec)
                return None
            path=posixpath.normpath(posixpath.join(posixpath.dirname(origin),spec))
            suffixes=['','.ts','.tsx','.js','.d.ts','/index.ts'] if ts else ['']
            dest=unique([path+s for s in suffixes if (root/(path+s)).is_file()],'local request '+spec)
            link(origin,dest)
            return dest
        def links(src,t):
            for stmt in imports(t):
                m=re.search(r"\bfrom\s+['\x22]([^'\x22]+)['\x22]\s*;?$",stmt)
                if m: yield stmt,ref(src,m[1])
        clause='import * as '+constructor.split('.')[0] if ts else 'import '+constructor
        first=unique([f for s,f in links(test,unit) if s.startswith(clause+' from ')],'value import')
        provider=first
        if ts:
            provider=unique([f for s,f in links(first,seen[first]) if re.match(r'export\s*\{default as '+owner+r'\}',s)],'re-export')
        done=set()
        while set(seen)-done:
            f=min(set(seen)-done)
            done.add(f)
            list(links(f,seen[f]))
        require(any(s.startswith('export default class '+owner) for s in imports(seen[provider])),'no default export')
    elif lang=='java':
        def package(t):
            return unique([t.text(n).split()[1].rstrip(';') for n in t.of('package_declaration')],'package')
        def qualified(n):
            return n.replace('.','/')+'.java'
        pkg=package(unit)
        provider='main/'+qualified(pkg+'.'+owner)
        t=link(test,provider)
        require(package(t)==pkg,'provider in another package')
        chain=test
        while True:
            tree=unit if chain==test else seen[chain]
            refs={}
            for s in imports(tree):
                name=s.split()[1].rstrip(';')
                refs[name.split('.')[-1]]=name
                if (root/('main/'+qualified(name))).is_file():
                    link(chain,'main/'+qualified(name))
                elif not (root/('tests/'+qualified(name))).is_file():external.add(name)
            parents=tree.of('superclass')
            if not parents:break
            parent=tree.identifiers(parents[0])[0]
            fullname=refs.get(parent,package(tree)+'.'+parent)
            dest='tests/'+qualified(fullname)
            if not (root/dest).is_file():
                require(fullname.startswith('junit.'),'unknown superclass '+fullname)
                break
            require(dest not in tests,'test cycle')
            tests.add(dest)
            link(chain,dest)
            chain=dest
        for f in list(seen):
            if f in tests:continue
            for s in imports(seen[f]):
                name=s.split()[1].rstrip(';')
                if name.startswith('java.'):external.add(name)
                else:link(f,'main/'+qualified(name))
    elif lang=='rust':
        cargo=tomllib.loads((root/'Cargo.toml').read_text())
        crate=cargo['package']['name']
        require('std' in cargo['features']['default'] and test in [v['path'] for v in cargo['test']],'feature or test')
        require('use '+crate+'::'+owner+';' in imports(unit),'unresolved use')
        lib=cargo['lib'].get('path','src/lib.rs')
        entry=link(test,lib)
        module=unique([s.split('::')[1] for s in imports(entry) if s.startswith('pub use crate::') and s.endswith('::'+owner+';')],'crate export')
        provider='src/'+module+'.rs'
        for n in entry.of('mod_item'):
            if entry.text(n).endswith(';'):link(lib,'src/'+n.name+'.rs')
        require(provider in seen,'absent module')
    else: raise ValueError(lang)
    t=seen[provider]
    choices=[]
    for n in t.of(*methods):
        if n.name!=r['op']:continue
        owners=t.enclosing(n,*classes)
        if not owners:continue
        c=owners[-1]
        if c.name==owner or (c.kind=='impl_item' and re.search(r'\b'+owner+r'\b',t.text(c).split('{')[0])):
            choices.append(n)
    method=unique(choices,'owner method')
    sources=sorted(set(seen)-tests)
    alternatives=[[f,n.line] for f in sources for n in seen[f].of(*methods) if n.name==r['op']]
    return dict(provider=provider,declaration=method.line,identifiers=t.identifiers(method),
        sources=sources,tests=sorted(tests),external=sorted(external),edges=edges,alternatives=alternatives),seen
