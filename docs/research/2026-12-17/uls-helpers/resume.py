# Recover only from the absent branch-to-report label after guard-incomplete.
from common import *
src=Path('/kit/publish.py').read_text().splitlines(True)
exec(''.join(src[:2]+src[3:9]+src[12:13]+src[18:41]))
calls=[json.loads(line)[1] for line in (logs/'py.jsonl').read_text().splitlines()
       if json.loads(line)[0]=='publication']
assert calls==['first','stale','substitution','second','record-earlier','guard-earlier',
               'record-incomplete','guard-incomplete']
assert git('branch','--show-current')=='main'
assert candidate==read(dst/'second.selection')['candidate']
assert git('rev-parse','substituted^')==candidate
for path in [v,e]:
    ref=dst/('substitution.'+Path(path).name)
    assert git('show','substituted:'+path)==ref.read_text().strip()
    shutil.copyfile(ref,repo/path)
publish('substituted','substituted',1)
exec("for key in ['current']:\n"+''.join(src[55:]))
