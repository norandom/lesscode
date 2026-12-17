from pathlib import Path
import json, hashlib

load = lambda file: json.loads(file.read_bytes())
sha = lambda data: hashlib.sha256(data).hexdigest()
for lang,operation,provider,call in [
    ('py','load','want_bytes','.load'),('ts','v4','rng','v4'),('js','v4','rng','v4'),
    ('java','nextToken','read','nextToken'),('rs','push_alphanumeric_data','length_bits_count','push_alphanumeric_data')]:
    project = Path('frozen')/lang
    spec = load(project/'spec.json')
    test = spec['regression']
    arm = Path('witness/records')/lang/'original'
    review = load(Path('discovery/records')/lang/'first.out')
    files = review['inventory']['files']
    inputs = load(arm/'inputs')
    for name,h in inputs.items():
        source = project/'base'/name if name!=test else project/'regression'
        assert h==files[name][1]==sha(source.read_bytes())
    rows = review['sites']
    hits = [span[0] for p,span,kind,_,v in rows if p==test and kind=='call' and v and v.endswith(call)]
    print(lang,len(inputs),'test',hits)
    for symbol in [operation,provider]:
        print(symbol,[(p,span[0]) for p,span,kind,_,v in rows if kind=='declaration' and v==symbol])
    writes = [(span[0],v[:50]) for p,span,kind,_,v in rows if kind=='write' and p==spec['site']
              and any(key in v for key in ['rnds[','position++','f.read()', 'self.bit_offset'])]
    print('write candidates',writes)
    if lang not in ('js','ts'):
        continue
    package = load(project/'base/package.json')
    print('typescript dependency',[k for k in ['dependencies','devDependencies'] if 'typescript' in package.get(k,{})])
    if lang=='js':
        assert '"typescript":' not in (project/'base/package-lock.json').read_text()
    events = load(arm/'receipt')['workers'][0][1]
    total = matched = 0
    for event in events:
        if event[3]!='load' or not event[-1]:
            continue
        path,h,changed,edits = event[4:]
        total+=len(edits)
        if lang=='ts':
            origin = path.removeprefix('dist/')[:-3]+'.ts'
            print(path,origin,len(edits),'same bytes',h==inputs[origin])
            continue
        data = (project/'regression' if path==test else project/'base'/path).read_bytes()
        assert sha(data)==h==inputs[path]
        source = data.decode('ascii')
        offsets = [0]
        for line in source.splitlines(True):
            offsets.append(offsets[-1]+len(line))
        boundaries = {offsets[line-1]+column for p,span,*_ in rows if p==path
                      for line,column in (span[:2],span[2:])}
        transformed = source
        for pos,code in edits:
            transformed = transformed[:pos]+code+transformed[pos:]
        assert sha(transformed.encode())==changed
        hits = [pos for pos,_ in edits if pos in boundaries]
        matched+=len(hits)
        print(path,'hits',hits,'missing',[pos for pos,_ in edits if pos not in boundaries])
    print('directly aligned',matched,'of',total)
