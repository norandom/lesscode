from pathlib import Path
import json

root = Path('records')
calls = list(map(json.loads, (root/'calls').read_text().splitlines()))
events = {}
elapsed = 0
for lang, key, mode, rc, t, u, cmd in calls:
    if lang == 'ts' and mode == 'build' and rc:
        key = 'unbuilt'
    assert (lang,key,mode) not in events and 0 < u-t < 45e9
    assert cmd[-2:] == [lang,mode]
    events[lang,key,mode] = rc
    elapsed += u-t
assert elapsed < 540e9 and len(events) == 86
print('calls',len(events),'seconds',elapsed/1e9)
assert events.pop(('ts','unbuilt','build')) == 1
assert 'TS2722' in (root/'ts/unbuilt/build.out').read_text()
cases = {
    'py': ('BadSignature','cursor 3','cursor 0','AssertionError','_make_keys_list','41 passed'),
    'ts': ('RangeError','after 64 128','after 0 0','ERR_ASSERTION','should not use native','pass 10'),
    'js': ('TypeError','after 64 128','after 0 0','ERR_ASSERTION','subsequent UUIDs','pass 5'),
    'java': ('EOF reached','after position 5','after position 4','AssertionFailedError','LexerTest','33 tests successful'),
    'rs': ('DataTooLong','after 1 [128]','after 0 []','assertion `left','test_data_too_long','49 passed'),
}
for lang,(error,old,new,failed,test,count) in cases.items():
    def read(key,file):
        return (root/lang/key/file).read_text()
    def logs(key,mode):
        return read(key,mode+'.out')+read(key,mode+'.err')
    base = json.loads(read('base','manifest'))
    reference = read('base','oracle.out')
    assert error in reference and old in reference
    assert test in logs('chosen','suite') + logs('chosen','oracle')
    if lang == 'java':
        assert 'testBackslashWithEscaping' in logs('other','suite')
        assert 'isEscapeDelimiter' in logs('other','suite')
    for key in ['base','chosen','other','fault','restored']:
        manifest = json.loads(read(key,'manifest'))
        assert base.keys() == manifest.keys()
        changed = [p for p in base if base[p] != manifest[p]]
        assert len(changed) == int(key not in ('base','restored'))
        if lang in ('ts','java'):
            assert events.pop((lang,key,'build')) == 0
        row = []
        for mode in ('suite','regression','oracle'):
            code = events.pop((lang,key,mode))
            hit = 'ULS240_CALLEE' in logs(key,mode)
            expect = (key == 'chosen' and (mode != 'regression' or lang not in ('ts','js'))
                      or key == 'other' and lang == 'java' and mode == 'suite')
            assert hit == expect, (lang,key,mode)
            bad = key == 'fault' and mode == 'regression'
            assert code == ((101 if mode == 'oracle' else 100) if lang == 'rs' else 1) * (bad or hit)
            if bad:
                assert failed in logs(key,mode)
            if mode == 'suite' and code == 0:
                assert count in logs(key,mode)
            row.append(code)
        observed = read(key,'oracle.out')
        if key == 'fault':
            assert error in observed and new in observed and old not in observed
        elif key != 'chosen':
            assert observed == reference
        print(lang,key,*row,*changed)
assert not events
