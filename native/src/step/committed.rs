//! Reconstruct a reviewed publication exclusively from Git objects. The
//! workflow supplies the selected check separately, even in a fresh clone.
use super::{declaration_of, Standing, Tree};
use crate::step::attempt::{evidence, Verified};
use crate::step::context::Context;
use crate::step::declaration::{Review, Revisions, POLICY};
use crate::step::revisions::{blob, commit_object, entries, is_ancestor, resolve, Entry};
use crate::step::{ledger, obligation, record, trees};
use std::collections::{BTreeMap, BTreeSet};
use std::path::Path;

fn parents(repo: &Path, revision: &str) -> Result<Vec<String>, String> {
    let bytes = commit_object(repo, revision)?;
    Ok(String::from_utf8_lossy(&bytes)
        .lines()
        .take_while(|line| !line.is_empty())
        .filter_map(|line| line.strip_prefix("parent ").map(str::to_owned))
        .collect())
}

fn selected(repo: &Path, tree: &Tree, branch: &str) -> Result<bool, String> {
    let Some(hash) = tree.get(POLICY) else {
        return Ok(false);
    };
    let bytes = blob(repo, hash)?;
    let policy: Vec<serde_json::Value> =
        serde_json::from_slice(&bytes).map_err(|e| e.to_string())?;
    Ok(policy.iter().any(|row| row["branch"] == branch))
}

// Check the parent policy too. Removing the declaration and policy together
// in E must not turn a reviewed candidate into an unrelated branch.
pub(super) fn reviewed(
    repo: &Path,
    revision: &str,
    tree: &Tree,
    branch: &str,
) -> Result<Option<(Standing, Option<String>)>, String> {
    let parents = parents(repo, revision)?;
    let mut required = crate::step::review_anchor::required() || selected(repo, tree, branch)?;
    if !required {
        for parent in &parents {
            if selected(repo, &trees::tree(repo, parent)?, branch)? {
                required = true;
                break;
            }
        }
    }
    if !required {
        return Ok(None);
    }
    let [candidate] = parents.as_slice() else {
        return Err("evidence needs exactly one parent".into());
    };
    let c = context(repo, branch, candidate)?;
    let standing = verify(&c, revision)?;
    Ok(Some((standing, Some(c.declaration.spec))))
}

fn context(repo: &Path, branch: &str, candidate: &str) -> Result<Context, String> {
    let step_tree = trees::tree(repo, candidate)?;
    let (path, declaration) = declaration_of(repo, &step_tree, branch)?
        .ok_or("missing required candidate declaration")?;
    let base = resolve(repo, &declaration.base)?;
    if !is_ancestor(repo, &base, candidate)? {
        return Err("candidate has another base".into());
    }
    let c = Context {
        repo: repo.to_owned(),
        path,
        declaration,
        step_tree,
        base_tree: trees::tree(repo, &base)?,
        revisions: Revisions {
            base,
            step: candidate.into(),
        },
    };
    obligation::mapping(&c)?;
    evidence::outputs(&c)?;
    let review = Review::select(&c)?.ok_or("missing base review")?;
    let roots = obligation::roots(&c, &review)?;
    for tree in [&c.base_tree, &c.step_tree] {
        for (path, hash) in tree {
            if roots.iter().any(|root| Path::new(path).starts_with(root)) {
                blob(repo, hash)?;
            }
        }
    }
    Ok(c)
}

type Objects = BTreeMap<String, Entry>;

fn objects(repo: &Path, revision: &str) -> Result<Objects, String> {
    let mut files = Objects::new();
    for entry in entries(repo, revision, "")? {
        if entry.path.contains('\u{fffd}') || files.insert(entry.path.clone(), entry).is_some() {
            return Err("ambiguous path in committed tree".into());
        }
    }
    Ok(files)
}

fn changes(repo: &Path, candidate: &str, after: &Objects) -> Result<BTreeSet<String>, String> {
    let before = objects(repo, candidate)?;
    let mut changed = BTreeSet::new();
    for path in before.keys().chain(after.keys()) {
        if before.get(path) != after.get(path) {
            changed.insert(path.clone());
        }
    }
    Ok(changed)
}

fn verify(c: &Context, revision: &str) -> Result<Standing, String> {
    let after = objects(&c.repo, revision)?;
    let mut changed = changes(&c.repo, &c.revisions.step, &after)?;
    let mut read = |name: &str| {
        let entry = after
            .get(name)
            .ok_or_else(|| format!("missing committed evidence {name}"))?;
        if entry.mode != "100644" || entry.kind != "blob" {
            return Err(format!("invalid evidence mode or type: {name}"));
        }
        changed.remove(name);
        blob(&c.repo, &entry.hash)
    };
    let bytes = read(&c.declaration.outputs.ledger)?;
    let row = ledger::last(&bytes)?;
    let date = row["date"].as_str().ok_or("missing date")?;
    let (entry, standing) = if row["result"] == ledger::OVERRIDDEN {
        let reason = row["reason"].as_str().ok_or("missing override reason")?;
        (
            record::overridden(c, date, reason)?,
            Standing::Overridden(reason.into()),
        )
    } else {
        let proof = Verified::selected(c)?;
        let entry = record::verified_entry(c, date, &proof, read)?;
        proof.current(c)?;
        (entry, Standing::Accepted)
    };
    if let Some(extra) = changed.first() {
        return Err(format!("unregistered evidence change: {extra}"));
    }
    let before = ledger::predecessor(c)?;
    if ledger::extend(before.as_deref(), entry)? != bytes {
        return Err("expected exactly one matching ledger append".into());
    }
    Ok(standing)
}
