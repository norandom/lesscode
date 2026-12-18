from pathlib import Path,PurePosixPath
import tarfile,zipfile,hashlib,json,re,os,time
w=Path(os.environ['W']);downloads=w/'downloads';out=w/'sources';out.mkdir(exist_ok=True)
archives={'py':'py.tgz','js':'js-src.tgz','ts':'ts-src.tgz','rs':'rs.tgz','java-src':'java.zip','java-test':'jtest.zip'}
total=0;count=0
for name,file in archives.items():
 dest=out/name;dest.mkdir()
 path=downloads/file
 if file.endswith('.zip'):
  with zipfile.ZipFile(path) as a:
   members=[(x.filename,x.file_size,lambda x=x:a.open(x)) for x in a.infolist() if not x.is_dir()]
   for raw,size,openfile in members:
    q=PurePosixPath(raw)
    assert not q.is_absolute() and '..' not in q.parts and size<30_000_000
    target=dest.joinpath(*q.parts);target.parent.mkdir(parents=True,exist_ok=True)
    with openfile() as f:data=f.read()
    assert len(data)==size
    target.write_bytes(data);total+=size;count+=1
 else:
  with tarfile.open(path,'r:*') as a:
   for x in a:
    if not x.isfile():continue
    q=PurePosixPath(x.name);parts=q.parts[1:]
    assert parts and not q.is_absolute() and '..' not in parts and x.size<30_000_000
    target=dest.joinpath(*parts);target.parent.mkdir(parents=True,exist_ok=True)
    data=a.extractfile(x).read();assert len(data)==x.size
    target.write_bytes(data);total+=x.size;count+=1
 assert count<=10_000 and total<=200_000_000
names={'py':('relative_seek','.py'),'js':('enqueue','.js'),'ts':('dequeue','.ts'),'java-src':('add','.java'),'rs':('try_push_str','.rs')}
rows={}
for name,base in sorted(((x,out/x) for x in archives),key=lambda p:p[0]):
 files=sorted(p for p in base.rglob('*') if p.is_file())
 manifests=[str(p.relative_to(base)) for p in files if p.name in {'package.json','pyproject.toml','Cargo.toml','pom.xml','tsconfig.json','tsconfig.esm.json'}]
 tests=[str(p.relative_to(base)) for p in files if ('test' in p.name.lower() or any(s in p.parts for s in ['tests','test','__tests__'])) and p.suffix in {'.py','.js','.ts','.java','.rs'}]
 generated=[str(p.relative_to(base)) for p in files if any(s in p.parts for s in ['dist','build','target','generated'])]
 tooling=[str(p.relative_to(base)) for p in files if any(s in p.parts for s in ['.github','scripts','tools'])]
 digest=hashlib.sha256()
 for p in files:
  digest.update(str(p.relative_to(base)).encode()+b'\0'+hashlib.sha256(p.read_bytes()).digest())
 methods=[]
 if name in names:
  method,ext=names[name]
  pattern={'py':r'^\s*def '+method+r'\s*\(', 'js':r'^\s*'+method+r'\s*\(', 'ts':r'^\s*(?:public\s+|private\s+)?'+method+r'\s*\(', 'java-src':r'\b(?:boolean|void|E)\s+'+method+r'\s*\(', 'rs':r'\bfn\s+'+method+r'\s*\('}[name]
  for p in files:
   if p.suffix!=ext or str(p.relative_to(base)) in tests:continue
   for n,line in enumerate(p.read_text(errors='replace').splitlines(),1):
    if re.search(pattern,line):methods.append([str(p.relative_to(base)),n,line.strip()[:120]])
 rows[name]=dict(files=len(files),bytes=sum(p.stat().st_size for p in files),snapshot=digest.hexdigest(),manifests=manifests,tests=len(tests),test_examples=tests[:12],generated=len(generated),tooling=len(tooling),methods=methods)
(w/'inventory.json').write_text(json.dumps(rows,indent=2)+'\n')
print('files',count,'bytes',total)
for k,v in rows.items():print(k,v['files'],'manifests',v['manifests'],'tests',v['tests'],'methods',v['methods'][:12])
