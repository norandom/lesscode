from common import *
import re,uuid
node=root/'tools/node'
for key in ['base','altered','pair','repair']:
    dst=logs/'cross'/key
    dst.mkdir(parents=True)
    w=root/'work/cross'/key
    shutil.copytree(root/'frozen/base',w)
    launch,=read(w/'package.json')['bin'].values()
    emit=Path(read(w/'tsconfig.esm.json')['compilerOptions']['outDir'])
    launcher=Path(launch)
    source=Path('src')/launcher.relative_to(emit)
    stmt=(w/source).read_text()
    imported,=re.findall(r"import '([^']+)'",stmt)
    handler=(w/launcher.parent/imported).resolve().relative_to(w)
    ts=Path('src')/handler.relative_to(emit).with_suffix('.ts')
    save(dst/'paths',list(map(str,[source,ts,launcher,handler])))
    if key=='base':
        for l in ['js','ts']:
            run(l,'boundary',w,[tool,'deconvolute','leads',w/'src',specs[l][0],'v3'],PATH='/absent')
    if key in ['altered','pair']:
        (w/source).write_text(stmt.replace("import '"+imported+"';","process.argv[3] = '!' + process.argv[3];\nawait import('"+imported+"');"))
    if key=='pair':
        (w/ts).write_text((w/ts).read_text().replace('const name = args.shift();',"const name = args.shift()?.replace(/^!/, '');",1))
    for path in [source,ts]:shutil.copyfile(w/path,dst/path.name)
    def call(l,tag,cmd,rc=0,**env):
        p=run(l,key+'-cross-'+tag,w,[node,*cmd],**env)
        assert p.returncode==rc,p.stderr[:250]
        return p
    call('ts','emit',['/trial/tools/node_modules/typescript/bin/tsc','-p','tsconfig.esm.json','--typeRoots','/trial/tools/node_modules/@types','--noEmitOnError'])
    shutil.copytree(w/source.parent,w/launcher.parent)
    save(dst/'files',manifest(w))
    shutil.copyfile(w/handler,dst/handler.name)
    assert b'pass 19' in call('ts','suite',['--test','dist/esm/test/v35.test.js']).stdout
    expected=lambda s:(str(uuid.uuid3(uuid.NAMESPACE_URL,s))+'\n').encode()
    name='example.com'
    args=['v3',name,'URL']
    assert call('ts','direct',[handler,*args]).stdout==expected(name)
    for i,ns in enumerate(['URL',' URL '] if key=='base' else ['URL']):
        cmd=[launcher,'v3',name,ns]
        plain=call('js','plain'+str(i),cmd,i)
        trace=dst/str(i)
        watch=call('js','traced'+str(i),['--import','/kit/trace.mjs',*cmd],i,TRACE=str(trace))
        target='!'+name if key=='altered' else name
        assert plain.stdout==watch.stdout==(b'' if i else expected(target))
        if i:assert all(b'TypeError: Invalid UUID' in p.stderr for p in (plain,watch))
        rows=list(map(json.loads,trace.read_text().splitlines()))
        bypath={k:a for k,_,_,a in rows}
        assert bypath[str(launcher)]==['v3',name,ns]
        assert bypath[str(handler)]==['v3','!'+name if key in ['altered','pair'] else name,ns]
        assert all(sha(w/k)==disk==loaded for k,disk,loaded,a in rows)
    if key=='base':
        (w/handler).unlink()
        assert b'ERR_MODULE_NOT_FOUND' in call('js','missing',[launcher,*args],1).stderr
