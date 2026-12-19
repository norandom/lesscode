use super::*;
use crate::adapters::driver::registry::embedded;
use crate::step::{obligation, plan::PlanArgs, revisions, trees};
use std::collections::BTreeMap;
use std::path::Path;

pub(super) struct Selection {
    pub contract: Contract,
    pub review: Review,
    pub plan: Value,
}

fn blob(c: &Context, tree: &trees::Tree, path: &str) -> R<Vec<u8>> {
    revisions::blob(
        &c.repo,
        tree.get(path)
            .ok_or_else(|| format!("missing reviewed input {path}"))?,
    )
}

fn declaration(c: &Context) -> R<String> {
    let mut doc = evidence::json(&blob(c, &c.step_tree, &c.path)?)?;
    doc.as_object_mut()
        .ok_or("invalid declaration")?
        .remove("base");
    Ok(digest(&doc))
}

fn command(c: &Context, r: &Review, p: &Contract) -> R<()> {
    let d = &c.declaration;
    let executable = d.test.first().ok_or("no test command")?;
    if !Path::new(executable).is_absolute()
        || !r.tools.contains_key(executable)
        || !r.tools.contains_key(&r.observer_source)
        || r.observer_source == r.projection
        || !d.test.contains(&r.observer_source)
        || d.env.keys().any(|k| k.starts_with("LESSCODE_"))
    {
        return Err("unreviewed launcher, observer or reserved environment".into());
    }
    if d.run.contains_key("expect_snapshot")
        || d.run.contains_key("expect_scope")
        || d.run.contains_key("exclusions")
        || d.run.get("workers").is_some_and(|n| n != 1)
        || d.setup
            .iter()
            .chain(d.build.iter())
            .chain(d.criteria.iter().map(|t| &t.command))
            .any(|cmd| {
                !cmd.first()
                    .is_some_and(|k| Path::new(k).is_absolute() && r.tools.contains_key(k))
            })
    {
        return Err("unreviewed command or conflicting scope settings".into());
    }
    if !p.valid()
        || p.declaration_sha256 != declaration(c)?
        || !d.scope.contains(&p.source)
        || d.scope.iter().any(|f| !c.base_tree.contains_key(f))
        || d.test_paths != [p.test.as_str()]
        || r.pairs.len() != if p.crossing.is_some() { 5 } else { 1 }
        || r.pairs[0].location != p.source
        || r.pairs[0].crossing
        || r.pairs[0].language != d.language
        || r.pairs[0].component.is_empty()
        || r.pairs[0].observations != ["ordered-state"]
    {
        return Err("unsupported or changed observation contract".into());
    }
    validate_tools(c, r, p)
}
fn validate_tools(c: &Context, r: &Review, p: &Contract) -> R<()> {
    for (name, hash) in &r.tools {
        if hash.len() != 64 || !hash.bytes().all(|b| b.is_ascii_hexdigit()) {
            return Err(format!("invalid tool identity {name}"));
        }
        if !Path::new(name).is_absolute()
            && (!crate::step::declaration::inside(name)
                || sha(&blob(c, &c.base_tree, name)?) != *hash
                || name == &p.source
                || name == &p.test)
        {
            return Err(format!("unreviewed tool {name}"));
        }
    }
    Ok(())
}

fn fixed(c: &Context, r: &Review, p: &Contract) -> R<()> {
    for name in [&r.observer_source, &r.projection] {
        if name == &p.source || name == &p.test || name == &c.path {
            return Err("observation inputs overlap".into());
        }
    }
    for path in trees::changed_paths(&c.base_tree, &c.step_tree) {
        if path != p.source && path != p.test && path != c.path && !components::endpoint(r, &path) {
            return Err(format!("changed fixed input {path}"));
        }
    }
    for file in &r.build_inputs {
        if file == &p.source
            || file == &p.test
            || !c.base_tree.keys().any(|k| Path::new(k).starts_with(file))
        {
            return Err(format!("missing or mutable build input {file}"));
        }
    }
    let modes = |revision: &str| -> R<BTreeMap<_, _>> {
        let mut files = BTreeMap::new();
        for f in revisions::entries(&c.repo, revision, "")? {
            if !f.is_plain_file() {
                return Err(format!("unsupported entry {}", f.path));
            }
            if f.path != c.path
                && !(components::endpoint(r, &f.path) && !c.step_tree.contains_key(&f.path))
            {
                files.insert(f.path, f.mode);
            }
        }
        Ok(files)
    };
    if modes(&c.revisions.base)? != modes(&c.revisions.step)? {
        return Err("changed paths or file modes".into());
    }
    Ok(())
}

pub(super) fn select(c: &Context, prior: Option<&str>) -> R<Selection> {
    obligation::mapping(c)?;
    evidence::outputs(c)?;
    let review = Review::select(c)?.ok_or("missing review")?;
    if review.schema != 2 {
        return Err("not an ordered observation".into());
    }
    let contract: Contract = serde_json::from_slice(&blob(c, &c.base_tree, &review.projection)?)
        .map_err(|e| format!("invalid projection: {e}"))?;
    command(c, &review, &contract)?;
    fixed(c, &review, &contract)?;
    let hash = |tree, path| blob(c, tree, path).map(|b| sha(&b));
    let before = hash(&c.base_tree, &contract.test)?;
    let tests = hash(&c.step_tree, &contract.test)?;
    if before != tests && contract.regression_sha256.as_ref() != Some(&tests) {
        return Err("unreviewed regression test".into());
    }
    let pack = embedded(&c.declaration.language).map_err(|e| e.to_string())?;
    let engine = sha(&fs::read(std::env::current_exe().map_err(io)?).map_err(io)?);
    let plan = json!({"receipt":"ordered-plan-v1","base":c.revisions.base,"candidate":c.revisions.step,
        "review":review,"contract":contract,"language":c.declaration.language,
        "base_source":hash(&c.base_tree,&contract.source)?,"step_source":hash(&c.step_tree,&contract.source)?,
        "original_test":before,"test":tests,"pack":pack.digest,"engine":engine,
        "tree":json_hash(&c.step_tree)?,"declaration":c.path});
    let mut selection = Selection {
        plan,
        contract,
        review,
    };
    caller_routes(c, &mut selection)?;
    if selection.contract.crossing.is_some() {
        selection.plan["boundary"] = components::plan(c, &selection)?;
    }
    selection.plan["prior_refusal"] = json!(prior);
    selection.plan["witnesses"] = json!(repair::history(c, &selection, prior)?);
    Ok(selection)
}

fn caller_routes(c: &Context, selection: &mut Selection) -> R<()> {
    if let Some(line) = selection.contract.call_line {
        use crate::scope::discovery::inventory::{committed, route};
        let p = &selection.contract;
        let r = &selection.review;
        for (arm, tree) in [("before", &c.base_tree), ("after", &c.step_tree)] {
            let files = committed(&trees::blobs(&c.repo, tree)?)?;
            let route = route::derive(
                &files,
                &c.declaration.language,
                &p.test,
                line,
                &p.source,
                &p.provider,
            )?;
            if route.entry.as_deref() != Some(&p.entry) {
                return Err("caller does not belong to the reviewed test entry".into());
            }
            let sources = route.sources.iter().cloned().collect::<Vec<_>>();
            if sources != c.declaration.scope
                || sources != r.sources
                || !route
                    .tests
                    .iter()
                    .all(|f| f == &p.test || r.build_inputs.contains(f))
            {
                return Err("caller and reviewed population differ".into());
            }
            selection.plan[arm] = json!(route);
        }
    }
    Ok(())
}
fn json_hash(t: &trees::Tree) -> R<String> {
    Ok(sha(&serde_json::to_vec(t).map_err(|e| e.to_string())?))
}

pub(in crate::step) fn plan(args: &PlanArgs) -> R<u8> {
    let path = args.declaration.as_deref().ok_or("missing declaration")?;
    if !crate::step::declaration::inside(path)
        || args.solver_path.is_some()
        || args.minimized_input.is_some()
        || args.workers.is_some_and(|n| n != 1)
    {
        return Err("invalid arguments for a single-worker observed plan".into());
    }
    let repo = args.repo.canonicalize().map_err(io)?;
    let work = std::path::absolute(&args.work).map_err(io)?;
    obligation::destinations(args, &repo, &work)?;
    let c = Context::open(&repo, path)?;
    let prior = repair::latest(&c, args.protect_refusal.as_deref())?;
    let selection = select(&c, prior.as_deref())?;
    fs::create_dir_all(&work).map_err(io)?;
    fs::write(work.join("obligation.json"), selection.plan.to_string()).map_err(io)?;
    crate::adapters::driver::cli::emit_json(&selection.plan, Some(&args.out))?;
    Ok(0)
}
