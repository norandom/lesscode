
pub(crate) fn preview(config: &RunConfig, pack: &Pack) -> Result<serde_json::Value, String> {
    use serde_json::json;
    let source = SourceSet {
        root: config.source_root.clone(),
        files: config.files.clone(),
        test_paths: config.test_paths.clone(),
    };
    let all = eligible_sites(&source, pack)?;
    assert!(all.len() <= 1000 && source.files.len() <= 8);
    let (sites, excluded) = select(all, &config.functions, &source, pack)?;
    let plan = planned(&source, &sites, pack, &config.identity())?;
    assert!(plan.jobs.len() <= 1000);
    let mut files = json!({});
    for f in &source.files {
        let selected: Vec<_> = sites.iter().filter(|s| s.file == *f).collect();
        let jobs: Vec<_> = plan.jobs.iter().filter(|j| j.site.file == *f).map(|j| {
            json!({"number":j.number,"site":j.site,"operator":j.operator,"sha256":j.sha256})
        }).collect();
        files[f] = json!({"functions":config.functions.get(f), "sites":selected, "jobs":jobs});
    }
    Ok(json!({"files":files, "excluded":excluded,"invalid":plan.invalid,"bare":plan.bare}))
}
