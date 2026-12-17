from common import *
import uuid

launcher='dist/esm/bin/uuid'
handler='dist/esm/uuid-bin.js'
for key,mark,undo in [('base','',False),('altered','!',False),('pair','!',True),('unseen','~',False)]:
    w=root/'work/cross'/key
    dst=logs/'cross'/key
    dst.mkdir(parents=True)
    shutil.copytree(root/'frozen/base',w)
    if mark:
        (w/'src/bin/uuid').write_text("#!/usr/bin/env node\nprocess.argv[3] = '"+mark+"' + process.argv[3];\nawait import('../uuid-bin.js');\n")
    if undo:
        src=w/'src/uuid-bin.ts'
        head,tail=src.read_text().split("case 'v5':")
        src.write_text(head+"case 'v5':"+tail.replace('const name = args.shift();',"const name = args.shift()?.replace(/^!/, '');"))
    run('ts',dst,'build',w,[node,'/trial/tools/node_modules/typescript/bin/tsc','-p','tsconfig.esm.json',
                             '--typeRoots','/trial/tools/node_modules/@types','--noEmitOnError'])
    shutil.copytree(w/'src/bin',w/'dist/esm/bin')
    save(dst/'files',manifest(w))
    assert b'pass 19' in run('ts',dst,'suite',w,[node,'--test','dist/esm/test/v35.test.js'])
    name='example.com'
    expected=lambda s:(str(uuid.uuid5(uuid.NAMESPACE_DNS,s))+'\n').encode()
    assert run('ts',dst,'direct',w,[node,handler,'v5',name,'DNS'])==expected(name)
    generated=plan('js',dst,w,'javascript',{launcher:'bin',handler:'handler'})
    for i,ns in enumerate(['DNS',' DNS '] if key in ['base','altered'] else ['DNS']):
        label=str(i)
        args=['v5',name,ns]
        token=uuid.uuid4().hex
        plain=run('js',dst,'plain'+label,w,[node,launcher,*args],i)
        traced=run('js',dst,'observed'+label,w,[node,'--import','/kit/loader.mjs',launcher,*args],i,
                   PLAN=str(dst/'plan.out'),TRACE=str(dst/label),ATTEMPT=token)
        received=mark+name
        actual=name if undo else received
        assert plain==traced==(b'' if i else expected(actual))
        if i:
            for stage in ['plain','observed']:
                assert 'TypeError: Invalid UUID' in (dst/(stage+label+'.err')).read_text()
        observed=events(dst,label,token,generated)
        handoff=[['receive',['v5',received,ns]],['call',actual,ns if i else str(uuid.NAMESPACE_DNS),[]]]
        entry=[['start',args]]
        assert observed==(entry+handoff if mark else handoff+([] if i else entry)),observed
    if key=='base':
        (w/handler).unlink()
        run('js',dst,'missing',w,[node,launcher,'v5',name,'DNS'],1)
        assert b'ERR_MODULE_NOT_FOUND' in (dst/'missing.err').read_bytes()
        run('ts',dst,'incomplete',w,[core,'deconvolute','probe',str(w),str(dst/'request')],3)
