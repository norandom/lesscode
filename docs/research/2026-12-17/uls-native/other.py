from common import *
import sys,compiled

def py_result(dst,token,generated):
    rows=list(map(json.loads,(dst/'events').read_text().splitlines()))
    assert len({tuple(r[:3]) for r in rows})==1 and rows[0][0]==token and rows[0][2].startswith('gw')
    assert {r[4]:r[5] for r in rows if r[3]=='module'}=={p:v['after'] for p,v in generated.items()}
    return [r[3:] for r in rows if r[3]!='module' and (r[3]!='want' or r[4] in ['_make_keys_list','loads'])],rows[0][1]

def exercise(lang,key):
    dst,w,spec=copy(lang,key)
    site,test=spec['site'],spec['regression']
    path=w/site
    js='src/main/java/org/apache/commons/csv/'
    if key=='unseen':
        a,b={'py':('self.loads(f.read(), salt)','self.loads(f.read(1), salt)'),
             'java':('position++;','position += current == EOF ? 2 : 1;'),
             'rs':('self.push_number_checked(length_bits, raw_data_len)?;',
                   'if raw_data_len >= (1 << length_bits) { self.push_mode_indicator(ExtendedMode::Data(mode))?; }\n        self.push_number_checked(length_bits, raw_data_len)?;')}[lang]
        s=path.read_text()
        assert s.count(a)==1
        path.write_text(s.replace(a,b))
    save(dst/'inputs',manifest(w))
    token=uuid.uuid4().hex
    def shell(stage,cmd):
        mode='build' if stage.startswith('build') else 'regression'
        rc=0 if mode=='build' or key=='base' else 100 if lang=='rs' else 1
        out=run(lang,dst,stage,w,['sh','-c',cmd,'run',lang,mode],rc,TRACE=str(dst/'events'),ATTEMPT=token)
        if mode=='regression':
            result=out+(dst/(stage+'.err')).read_bytes()
            checks={'java':[b'1 tests successful',b'AssertionFailedError'],'rs':[b'1 test run: 1 passed',b'assertion `left'],
                    'py':[b'1 passed',b'AssertionError']}
            assert checks[lang][bool(rc)] in result
        return 0
    cmd=script(lang,'regression')
    if lang=='py': cmd=cmd.replace('pytest -n','pytest --assert=plain -n')
    if lang=='java': shell('build-plain',script(lang,'build'))
    shell('plain',cmd)
    grammar,roles={'py':('python',{site:'stream','src/itsdangerous/encoding.py':'encoding',test:'stream-test'}),
                   'java':('java',{site:'reader',test:'reader-test'}),
                   'rs':('rust',{site:'bits','src/types.rs':'mode',test:'bits-test'})}[lang]
    generated=plan(lang,dst,w,grammar,roles)
    install(w,generated)
    if lang=='java': (w/js/'Witness.java').write_text(compiled.java)
    if lang=='rs':
        with (w/'src/lib.rs').open('a') as f: f.write(compiled.rust)
    if lang=='py':
        cmd=cmd.replace('src:/trial/tools/py','src:/trial/tools/py:/kit').replace('pytest --','pytest -p native_events --')
    else:
        compiled.build(lang,shell)
    built=manifest(w)
    save(dst/'built',built)
    shell('observed',cmd)
    if lang=='py':
        values,pid=py_result(dst,token,generated)
        p={'base':3,'fault':0,'unseen':1}[key]
        s=repr(b'b' if key=='unseen' else b'bad')
        assert values==[['test','test_bad_stream_is_consumed'],['want','_make_keys_list',"'fixture'"],
                        ['load-call',0],['loads',p,s],['want','loads',s],['error','BadSignature'],['end',p]],values
    else:
        compiled.collect(lang,w,dst,token)
        f,=dst.glob('event.*')
        rows=list(map(json.loads,f.read_text().splitlines()))
        assert len({tuple(r[:3]) for r in rows})==1
        loads={r[4]:r[5] for r in rows if r[3]=='load'}
        assert loads and all(built[p]==h for p,h in loads.items())
        values=[r[3:] for r in rows if r[3]!='load']
        expected=compiled.oracle(lang,test,key=='fault',loads)
        if key=='unseen':
            for e in expected[-2:]: e[-1]='2' if lang=='rs' else '6'
        assert values==expected,values
    save(dst/'ordered',values)

if __name__=='__main__':
    for lang in sys.argv[1:]:
        try:
            for key in ['base','fault','unseen']: exercise(lang,key)
        except Exception:
            import traceback
            traceback.print_exc()
            print('STOP',lang)
