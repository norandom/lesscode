//! An additional obligation of an ordered check. Keep the primary mutation
//! run and the integrated import in different copies of the same Git tree.
use super::*;
use crate::adapters::ordered::Import;
use crate::scope::discovery::inventory;
use crate::step::{check_runs, declaration, revisions, trees};
use std::collections::{BTreeMap, BTreeSet};
use std::path::Path;

use crate::adapters::import_trace::{self as trace, Binding};

pub(super) fn endpoint(r: &Review, path: &str) -> bool {
    r.pairs.iter().any(|p| p.crossing && p.location == path)
}

fn paths(r: &Review) -> [&str; 4] {
    std::array::from_fn(|i| r.pairs[i + 1].location.as_str())
}

fn binding(s: &Selection) -> Binding<'_> {
    Binding {
        paths: paths(&s.review),
        test: &s.contract.test,
        expected: &s.plan["boundary"],
    }
}

fn validate(c: &Context, s: &Selection, x: &Import) -> R<()> {
    let r = &s.review;
    let [a, b, d, e] = paths(r);
    for (p, (lang, role)) in r.pairs[1..].iter().zip(Import::ROLES) {
        let name = &p.location;
        if !p.crossing
            || p.component.trim().is_empty()
            || p.language != lang
            || p.observations != [role]
            || !declaration::inside(name)
            || !c.base_tree.contains_key(name)
            || c.is_judged(name)
            || c.is_own(name)
            || r.tools.contains_key(name)
            || name == &r.projection
            || name == declaration::POLICY
            || !r.sources.contains(name)
            || r.build_inputs
                .iter()
                .any(|root| Path::new(name).starts_with(root))
        {
            return Err(format!("invalid {role} endpoint {name}"));
        }
    }
    if BTreeSet::from([a, b, d, e]).len() != 4
        || r.pairs[1].component != r.pairs[2].component
        || r.pairs[3].component != r.pairs[4].component
        || r.pairs[1].component == r.pairs[3].component
        || !Path::new(&x.node).is_absolute()
        || !r.tools.contains_key(&x.node)
        || !declaration::inside(&x.probe)
        || !r.tools.contains_key(&x.probe)
        || x.request.is_empty()
        || x.inputs.is_empty()
        || x.inputs.len() > 32
        || x.inputs.iter().any(Vec::is_empty)
        || x.artifacts.iter().any(|row| {
            row[0] != row[1]
                || row
                    .iter()
                    .any(|h| h.len() != 64 || !h.bytes().all(|b| b.is_ascii_hexdigit()))
        })
    {
        return Err("invalid import contract".into());
    }
    Ok(())
}

pub(super) fn plan(c: &Context, s: &Selection) -> R<Value> {
    let x = s.contract.crossing.as_ref().ok_or("missing import")?;
    validate(c, s, x)?;
    let hashes = |tree: &trees::Tree| {
        paths(&s.review)
            .map(|p| {
                tree.get(p)
                    .map(|id| revisions::blob(&c.repo, id).map(|b| sha(&b)))
                    .transpose()
            })
            .into_iter()
            .collect::<R<Vec<_>>>()
    };
    let original = hashes(&c.base_tree)?;
    if json!(original) != json!(x.artifacts[0]) {
        return Err("wrong original endpoint".into());
    }
    Ok(
        json!({"interface":Import::INTERFACE,"direction":[s.review.pairs[1].component,s.review.pairs[3].component],
      "transformations":Import::TRANSFORMS,"base":original,"step":hashes(&c.step_tree)?}),
    )
}

fn component(root: &Path, argv: &[&str], env: BTreeMap<String, String>) -> Value {
    let args = argv.iter().map(|s| s.to_string()).collect::<Vec<_>>();
    let result = check_runs::component(root, &args, &env);
    json!({"command":args,"exit":result.exit_code,"output":result.output,"error":result.launch_error,"timeout":result.timed_out})
}

fn run(
    c: &Context,
    s: &Selection,
    x: &Import,
    local: &CheckArgs,
    side: &str,
    row: &mut Value,
) -> R<()> {
    let rev = if side == "base" {
        &c.revisions.base
    } else {
        &c.revisions.step
    };
    let root = local
        .work
        .canonicalize()
        .map_err(io)?
        .join(format!("import-{side}"));
    let bound = binding(s);
    for (name, cmd) in bound.commands(x) {
        let dir = root.join(name);
        trees::fresh_copy(&c.repo, rev, &dir)?;
        row[name] = component(&dir, &cmd, Default::default());
    }
    let joint = root.join("joint");
    trees::fresh_copy(&c.repo, rev, &joint)?;
    let snapshot = trace::inspect(&joint, &bound, x, side, row)?;
    row["snapshot"] = json!(snapshot);
    row["cases"] = json!([]);
    for (index, input) in x.inputs.iter().enumerate() {
        let case = trace::observe(
            &joint,
            &bound,
            x,
            input,
            &format!("{}-{index}", row["ticket"].as_str().unwrap()),
            component,
            evidence::disk,
        )?;
        row["cases"].as_array_mut().unwrap().push(case);
    }
    inventory::read(&joint, Some(&snapshot))?;
    Ok(())
}

pub(super) fn check(
    c: &Context,
    s: &Selection,
    x: &Import,
    local: &CheckArgs,
    v: &mut Verdict,
    doc: &mut Value,
    gaps: &mut Vec<String>,
) {
    for side in ["base", "step"] {
        let mut row = json!({"ticket":format!("{}-{side}-import",doc["run"].as_str().unwrap())});
        if let Err(e) = run(c, s, x, local, side, &mut row) {
            row["gap"] = json!(e);
            gaps.push(format!("{side} import: {e}"));
        }
        doc["boundary"][side] = row;
    }
    match trace::compare(&binding(s), doc, x) {
        Ok(changes) if changes.is_empty() => v.pass(
            "integrated import",
            "ordered request, conversion and result matched",
        ),
        Ok(changes) => {
            doc["boundary"]["differences"] = json!(changes);
        }
        Err(e) => gaps.push(e),
    }
}

pub(super) fn complete(s: &Selection, doc: &Value) -> R<()> {
    match &s.contract.crossing {
        Some(x)
            if doc["boundary"].get("differences").is_none()
                && trace::compare(&binding(s), doc, x)?.is_empty() =>
        {
            Ok(())
        }
        None if doc.get("boundary").is_none() => Ok(()),
        _ => Err("inconsistent integrated import".into()),
    }
}
