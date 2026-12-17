from common import *
import sys
lang=sys.argv[1]
if lang=='js':
    assert not (root/'tools/node_modules').exists() and not shutil.which('tsc')
    assert subprocess.run([node,'-e',"try{require.resolve('typescript');process.exit(1)}catch{}"]).returncode==0
for key in ['base','rename','reverse','fault','unseen']:
    dst,w,spec=copy(lang,key)
    path=w/spec['site']
    source=path.read_text()
    if key=='rename': source=source.replace('rnds','poolBytes')
    if key=='reverse':
        lines=source.splitlines(True)
        a,b=[i for i,l in enumerate(lines) if l.strip().startswith(('rnds[6] =','rnds[8] ='))]
        lines[a],lines[b]=lines[b],lines[a]
        source=''.join(lines)
    if key=='unseen': source=source.replace('| 0x40','| 0x50')
    path.write_text(source)
    save(dst/'inputs',manifest(w))
    if lang=='ts':
        run(lang,dst,'build',w,['sh','-c',script(lang,'build'),'run',lang,'build'])
    prefix='dist/src/' if lang=='ts' else 'src/'
    test='dist/src/test/failure.test.js' if lang=='ts' else spec['regression']
    roles={prefix+'v4.js':'bytes',prefix+'rng.js':'rng',test:'uuid-test'}
    cmd=script(lang,'regression')
    def execute(stage,body,**env):
        out=run(lang,dst,stage,w,['sh','-c',body,'runner',lang,'regression'],int(key in ('fault','unseen')),**env)
        assert (b'ERR_ASSERTION' if key in ('fault','unseen') else b'pass 1') in out
    execute('plain',cmd)
    generated=plan(lang,dst,w,'javascript',roles)
    token=uuid.uuid4().hex
    execute('observed',cmd.replace('exec node --','exec node --import /kit/loader.mjs --'),
            PLAN=str(dst/'plan.out'),TRACE=str(dst/'events'),ATTEMPT=token)
    actual=events(dst,'events',token,generated)
    byte=80 if key=='unseen' else 64
    state=[0,0] if key=='fault' else [byte,128]
    writes=[[0,128],[64,128]] if key=='reverse' else [[byte,0],[byte,128]]
    assert actual==[['test',test],['v4',0,0],*([['write',*v] for v in writes]),
                    ['error','RangeError' if lang=='ts' else 'TypeError',*state],['end',*state]],actual
    if key=='base' and lang=='js':
        old=read(root/'previous/records/js/original/receipt')['workers'][0][1]
        earlier={r[4]:[i for i,_ in r[-1]] for r in old if r[3]=='load' and r[-1]}
        now={p:[i for i,_ in v['edits']] for p,v in generated.items()}
        assert earlier==now,(earlier,now)
    if key=='base':
        run(lang,dst,'no-node',w,['/usr/bin/env','node','--test',test],127,PATH='/missing')
        original=read(dst/'request')
        for label,content in [('stale',path.read_text()+'\n'),('ambiguous',path.read_text()+'\nfunction other(a){}\n'),
                              ('omitted',path.read_text().replace('rnds[6] =','rnds[3] ='))]:
            p=w/(prefix+'v4.js')
            orig=p.read_bytes()
            p.write_text(content if lang=='js' else orig.decode()+('\nfunction other(a){}' if label=='ambiguous' else '\n'))
            if lang=='ts' and label=='omitted': p.write_bytes(orig.replace(b'rnds[6] =',b'rnds[3] ='))
            req=read(dst/'request')
            if label!='stale': req[prefix+'v4.js'][2]=sha(p)
            save(dst/label,req)
            run(lang,dst,label,w,[core,'deconvolute','probe',str(w),str(dst/label)],3)
            assert ('stale' if label=='stale' else 'ambiguous or missing') in (dst/(label+'.err')).read_text()
            p.write_bytes(orig)
