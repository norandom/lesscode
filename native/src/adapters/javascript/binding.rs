//! Exact namespace imports of source values. Emitted and runtime modules need separate evidence.
use super::{Proof, SgNode, Use};

pub(super) fn definition(node: &SgNode, parent: &SgNode) -> bool {
    node.kind() == "function_declaration"
        && parent.kind() == "export_statement"
        && parent.parent().is_some_and(|p| p.kind() == "program")
        && parent
            .text()
            .split_whitespace()
            .take(2)
            .eq(["export", "function"])
}

pub(super) fn namespace(u: &Use, path: &str) -> Proof {
    if u.facts.occurrences(u.receiver) != 2 {
        return Err("possible local capture or reassignment");
    }
    let edges = u.inventory.files[u.file]
        .modules
        .as_ref()
        .ok_or("no module index")?;
    let found = edges.dependencies.iter().any(|e| {
        if e.target.as_deref() != Some(path) || (e.line, e.column) >= u.at() {
            return false;
        }
        let Some(import) = u.facts.top.get(&(e.line, e.column)) else {
            return false;
        };
        let prefix = format!("import * as {} from ", u.receiver);
        import
            .trim_end_matches(';')
            .strip_prefix(&prefix)
            .is_some_and(|s| s == format!("'{}'", e.request) || s == format!("\"{}\"", e.request))
    });
    if !found {
        return Err("no matching static namespace value import");
    }
    Ok("explicit namespace value and direct function export")
}

pub(super) fn resolve(u: &Use, path: &str) -> Proof {
    for p in [u.file, path] {
        let c = &u.inventory.files[p];
        if c.module.as_deref() != Some("module") && c.dialect != "mjs" {
            return Err("ES module identity unavailable");
        }
    }
    namespace(u, path)
}
