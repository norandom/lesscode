from common import *
dst=logs/'publication'
dst.mkdir()
repo=root/'checkout'
prev=root/'previous/records'
decl='.kiro/specs/trial/step.json'
def git(*args):
    return subprocess.check_output(['git','-c','user.name=Trial','-c','user.email=trial@example.org',*args],
                                   cwd=repo if repo.exists() else root).decode().strip()
git('clone','-qb','main',str(prev/'fresh.bundle'),str(repo))
git('switch','-qC','main','HEAD^')
assert git('rev-parse','HEAD')==read(prev/'fresh.selection')['candidate']
d=read(repo/decl)
d['observation_v1']['report']='native-probe.json'
d['criteria'][0]['command']=['python3','-B','/kit/criterion.py']
save(repo/decl,d)
shutil.copyfile(logs/'py/base/ordered',repo/'tests/reference.txt')
git('commit','-qam','Select generated observations')
candidate=git('rev-parse','HEAD')
v,e,ledger=[d['outputs'][k] for k in ('verdict','evidence','ledger')]
def step(label,cmd,rc,*args,**env):
    result=run('py',dst,label,repo,[core,'step',cmd,*args],rc,**env)
    assert b'not a step' not in result
def check(label,code,**env):
    step(label,'check',code,'--declaration',decl,'--work',str(root/'publication'/label),'--workers','2',**env)
    selection,=(repo/'.git/lesscode/observations').glob('*/expected.json')
    s=read(selection)
    save(dst/(label+'.selection'),s)
    if code==3:
        assert s['status']=='incomplete'
        return
    assert s['candidate']==candidate and read(repo/v)['run']==s['run']
    for path in [v,e]:
        shutil.copyfile(repo/path,dst/(label+'.'+Path(path).name))
    if code==0:
        assert s['status']=='observed' and sha(repo/v)==s['verdict_sha256']
        assert read(repo/e)['criteria'][0]['observation']['worker']==read(dst/s['run']/'report')['worker']
    return s['run']
def publish(label,rev,code):
    step('record-'+label,'record',code,'--declaration',decl)
    step('guard-'+label,'guard',code,'--branch','main','--revision',rev)
def branch(key):
    git('switch','-qc',key)
    git('add','-f',v,e)
    git('commit','-qm',key)
    git('switch','-q','main')
first=check('first',0)
branch('earlier')
check('stale',2,TRIAL_PRIOR=str(dst/first/'report'))
branch('incomplete')
second=check('second',0)
assert first!=second
for key in ['earlier','incomplete','current']:
    for path in [v,e]:
        label={'earlier':'first','incomplete':'stale','current':'second'}[key]
        shutil.copyfile(dst/(label+'.'+Path(path).name),repo/path)
    if key=='current':
        step('record-current','record',0,'--declaration',decl)
        step('repeat-current','record',0,'--declaration',decl)
        assert len((repo/ledger).read_text().splitlines())==1
        git('switch','-qc','current')
        git('add','-f',v,e,ledger)
        git('commit','-qm','Publish selected result')
        step('guard-current','guard',0,'--branch','main','--revision','HEAD')
        git('switch','-q','main')
    else:
        publish(key,key,1)
git('bundle','create',str(dst/'result.bundle'),'--branches')
with (repo/'tests/reference.txt').open('a') as f: f.write('\n')
check('dirty',3)
git('restore','tests/reference.txt')
for path in [v,e]:
    shutil.copyfile(dst/('second.'+Path(path).name),repo/path)
publish('revoked','current',1)
