from pathlib import Path
import os,shutil
a,k=map(Path,[os.environ['A'],os.environ['K']])
for n in ['check','selection','invocation','record','verdict']:
    shutil.copyfile(a/(n+'.rs'),a/(n+'.prior'))
def edit(n,old,new):
    p=a/(n+'.rs')
    t=p.read_text()
    assert t.count(old)==1,(n,old)
    p.write_text(t.replace(old,new))
p=a/'selection.rs'
p.write_text(p.read_text().split('pub(crate) fn repair(')[0]+(k/'replay.rs').read_text())
edit('selection','if std::path::Path::new("/kit/review.json").is_file() {','if c.declaration.observation_v1.as_ref().is_some_and(|o|o.invocation) {')
edit('check','    verdict.repair=selection::repair(context)?;\n','')
edit('check','            judge_by_runs(context, pack, args, &mut verdict, watch)?;', '''            if context.declaration.observation_v1.as_ref().is_some_and(|o|o.reviewed.is_some()){
                verdict.repair=Some(selection::replay(context,args,pack,selected.as_ref().ok_or("missing selection")?)?);
            }
            judge_by_runs(context, pack, args, &mut verdict, watch)?;''')
for name in ['verdict','evidence']:
    edit('verdict',f'let path = context.repo.join(&context.declaration.outputs.{name});',
        f'let path = super::attempt::selection::output(context,self,&context.declaration.outputs.{name})?;')
edit('record','    let (found, _) = standing(','''    if let Err(why)=super::attempt::selection::present(context) {
        println!("step {}: not recorded: {why}",declaration.step);
        return Ok(1)
    }
    let (found, _) = standing(''')
for key in ['pins','refs']:
    edit('invocation',f'let {key}=parse(&read(Path::new("/kit/review.json"))?)?;',f'''let {key}=parse(&read(Path::new("/kit/review.json"))
        .map_err(|_|"missing active review, restore the reviewed policy and run step check")?)?;''')
edit('invocation','"inactive policy or revision"','"inactive policy or revision, select the reviewed revision and run step check"')
