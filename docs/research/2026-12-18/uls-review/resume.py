from session import *
assert l=='py' and b'Permission denied' in (d/'old-record.err').read_bytes()
assert read(d/'repair.expected.json')['candidate']==git('rev-parse','HEAD^')
assert json.loads((repo/ledger).read_bytes())['verdict_sha256']==sha(repo/v)==sha(d/'repair.verdict.json')
assert not git('status','--porcelain')
rev=git('rev-parse','HEAD')
before=sha(repo/ledger)
for verb,args in [('record',['--declaration',decl]),('guard',['--branch','main','--revision','HEAD'])]:
    p=run(l,'old-resume-'+verb,repo,[root/'tools/old','step',verb,*args])
    assert p.returncode==3 and b'unknown field ' in p.stderr+p.stdout and b'reviewed' in p.stdout+p.stderr
clone=root/'clones'/l
git('clone','-q',str(repo),str(clone))
assert not (clone/'.git/lesscode').exists()
both('fresh-',1,rev,clone)
with (repo/op).open('ab') as f:f.write(b'\n')
commit('stale input',op)
both('stale-',1)
assert sha(repo/ledger)==before
(d/'history.bundle').rename(d/'published.bundle')
git('bundle','create',str(d/'history.bundle'),'--branches')
