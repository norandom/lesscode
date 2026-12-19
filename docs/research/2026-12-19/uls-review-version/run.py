from readers import *
import execute
def configure(n):
    os.environ['SCHEMA']=str(n)
    for path in ('oracle.json','capture_worker.py' if f.py else 'watch.cjs'):
        shutil.copy(path,repo/path)
    init()
    (repo/f.test).write_text(f.protected)
    git('add','-f',d,f.test)
    git('commit','-qm','pin')
def routing():
    for n in (1,9,2):
        configure(n)
        old=step[0]
        step[0]='/trial/base'
        expected='no expected attempt' if n==1 else 'unknown schema'
        before=call(record,1 if n==1 else 3,expected)
        step[0]=old
        if n==2:
            call(record,1,'no expected attempt')
            break
        assert before==call(record,1 if n==1 else 3,expected)
        if n==1:
            # Both versions must dispatch to the legacy planner. Stop before project execution.
            work.mkdir()
            args=['plan','--declaration',d,'--work',str(work),'--out',str(result/'check.plan')]
            step[0]='/trial/base'
            previous=call(args,3,'fresh --work')
            step[0]=old
            assert previous==call(args,3,'fresh --work')
            work.rmdir()
        repo.rename(repo.with_name(lang+'-schema'+str(n)))
        result.rename(result.with_name(lang+'-schema'+str(n)+'-results'))
        shutil.copytree(f.clean,repo)
def run():
    routing()
    change('fault',f.fault)
    fault=check('fault',1)
    change('second',f.intervening)
    second=check('second',1)
    assert read(e)['witness']['root']==fault
    equivalent=f.original.replace(f.old,'max(0, self._index + count)' if f.py else 'this.#head = (node);')
    assert equivalent!=f.original
    change('equivalent',equivalent)
    path=select().parent/'last-refusal'
    assert path.read_text()==second
    path.write_text('a'*64)
    call(['check','--declaration',d,'--work',str(work)],3,'missing refusal')
    path.write_text(second)
    check('equivalent',0)
    publish('equivalent')
    change('repair',f.original)
    check('partial',2)
    assert read(e)['invocation']['status']=='partial'
    assert read(e)['history']['first']['id']==fault
    assert read(e)['history']['latest']['id']==second
    partial()
    first()
    final()
run()
