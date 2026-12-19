//! Closed, flat reviewed import root. No package search or object dispatch.
use super::{Proof, SgNode, Use};

pub(super) fn definition(node: &SgNode, parent: &SgNode) -> bool {
    node.kind() == "function_definition" && parent.kind() == "module"
}

pub(super) fn resolve(u: &Use, path: &str) -> Proof {
    let module = path.strip_suffix(".py").ok_or("expected Python source")?;
    if module.contains('/')
        || u.file.contains('/')
        || u.inventory
            .files
            .contains_key(&format!("{module}/__init__.py"))
    {
        return Err("unestablished Python search path or package");
    }
    let import = format!("import {module} as {}", u.receiver);
    if !u.facts.imports(u.at()).any(|s| s == import) {
        return Err("no preceding direct module alias for this provider");
    }
    if u.facts.occurrences(u.receiver) != 2 {
        return Err("possible alias rebinding or shadowing");
    }
    Ok("explicit module alias under reviewed Python root, ordinary imports assumed")
}
