from pathlib import Path
p=Path('native/src/step')
def edit(file,old,new):
    s=file.read_text()
    assert s.count(old)==1,old
    file.write_text(s.replace(old,new))
edit(p/'declaration.rs','if self.schema != 1 || self.observer.trim().is_empty() {','''let concrete=self.schema==2 && self.observer=="uls-351"
            && matches!(d.language.as_str(),"python"|"javascript") && self.pairs.len()==1
            && self.pairs[0].language==d.language && !self.pairs[0].crossing
            && self.pairs[0].observations==["ordered-state"];
        if !(self.schema==1 || concrete) || self.observer.trim().is_empty() {''')
f=p/'publication.rs'
edit(f,'c.declaration.observer.as_deref()==Some("uls-351")','matches!(Review::select(c),Ok(Some(r)) if r.schema==2)')
edit(f,'let py=d.language=="python";','''let py=d.language=="python";
    let observer=if py {"capture_worker.py"}else{"watch.cjs"};
    let policy_file=|name:&str|revisions::blob(&c.repo,&c.base_tree[name]);
    need(review.schema==2 && review.observer_source==observer && review.projection=="oracle.json"
      && digest(&parse(&policy_file("oracle.json")?)?)==digest(&oracle())
      && sha(&policy_file(observer)?)==review.tools[observer],"unreviewed observer")?;''')
edit(f,'a:Attempt,args:&CheckArgs','a:Attempt,_args:&CheckArgs')
# A v1 plan and the generic driver must never acquire trial obligations.
f=Path('native/src/adapters/driver/run_command.rs')
edit(f,'let selection = selected::before(&config, &args)?;', '''let use_worker=config.test.get(1).is_some_and(|x|x=="/trial/probe.py")
        && config.test.len()==4 && config.test[3].len()>64 && args.no_reuse && args.only==[1];
    let selection=use_worker.then(||selected::before(&config,&args)).transpose()?;''')
edit(f,'''    let evidence = selected::collect(&config, &selection, &batch, review.as_ref().unwrap());
    let partial = evidence["gap"].is_string();
    review.as_mut().unwrap()["worker"] = evidence;''','''    let mut partial=false;
    if let Some(selected)=selection {
        let captured=selected::collect(&config,&selected,&batch,review.as_ref().unwrap());
        partial=captured["gap"].is_string();
        review.as_mut().unwrap()["worker"]=captured;
    }''')
