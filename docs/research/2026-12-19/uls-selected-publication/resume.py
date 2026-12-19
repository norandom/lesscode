"""One apparatus correction. Preserve the actual clean attempt as first."""
from readers import *
assert read(select())['status']=='complete'
ticket=read(select())['run']+'-step'
assert read(Path('raw')/ticket/'config.json')['env']['DROP']=='0'
for x in [e,v,select()]:
    (result/('first.'+x.name)).write_bytes(x.read_bytes())
row,commit=publish('first')
plan=work/'obligation.json'
plan.rename(work/'hold')
call(['check','--declaration',d,'--work',str(work)],3,'stale plan')
assert read(select())['status']=='incomplete'
reject('interrupted','interrupted check',row)
(work/'hold').rename(plan)
# The first caller built an env but omitted it from call(). Pass it explicitly.
call(['check','--declaration',d,'--work',str(work)],2,env=dict(os.environ,TRIAL_DROP='1'))
for x in [e,v,select()]:
    (result/('partial.'+x.name)).write_bytes(x.read_bytes())
assert read(e)['invocation']['status']=='partial'
assert read(e)['history']['first']['id']==read(result/'fault.expected.json')['run']
assert read(e)['history']['latest']['id']==read(result/'second.expected.json')['run']
partial()
final()
