from session import *
assert l=='js'
assert git('rev-parse','main')==git('rev-parse','future')==read(d/'initial')['head']
assert git('rev-parse','main^')==read(d/'fault.expected.json')['candidate']
assert b'need exactly one local counterexample' in (d/'ambiguous.err').read_bytes()
assert not (d/'other.out').exists()
git('branch','-m','future','before-crossing')
(d/'history.bundle').rename(d/'pre-crossing.bundle')
try:
    crossing()
    publish()
finally:
    git('bundle','create',str(d/'history.bundle'),'--branches')
