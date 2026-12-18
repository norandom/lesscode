from live import *
assert l=='js'
assert git('rev-parse','main')==read(prior/'initial')['head']
assert read(d/'altered.expected.json')['status']=='refused'
assert b'changes tests (worker.json) and code under test (index.js) together' in (d/'altered.out').read_bytes()
assert not (job/'altered').exists() and not (d/'equivalent-parent.out').exists()
assert not any((repo/f).exists() for f in [v,e,ledger])
(d/'history.bundle').rename(d/'initial.bundle')
try:
    h=git('rev-parse','HEAD^{tree}')
    git('switch','-qc','equivalent','main^^')
    op=read(repo/'worker.json')['op']
    with (repo/op).open('ab') as f:f.write(b'\n')
    equal=commit('different bytes without state difference',op)
    git('switch','-q','main')
    assert branch('equivalent-parent',make(h,equal))==3
    assert branch('pair','refs/test/cross')==1
    assert read(d/'pair.verdict.json')['reasons']==['crossing changed']
    interruption()
    publish()
finally:
    git('bundle','create',str(d/'history.bundle'),'--branches')
