//! Single reviewed source root, unnamed package and a fixed static signature.
use super::{Facts, Proof, SgNode, Use};
pub(super) fn definition(node: &SgNode, parent: &SgNode) -> bool {
    node.kind() == "method_declaration"
        && parent.kind() == "class_body"
        && parent
            .parent()
            .and_then(|n| n.parent())
            .is_some_and(|n| n.kind() == "program")
        && node
            .text()
            .split_whitespace()
            .take(2)
            .eq(["public", "static"])
        && node.field("parameters").is_some_and(|p| p.text() == "()")
        && node.field("body").is_some()
}

pub(super) fn resolve(u: &Use, path: &str, target: &Facts) -> Proof {
    if u.file.contains('/')
        || path != format!("{}.java", u.receiver)
        || u.facts.occurrences(u.receiver) != 1
        || target.top.len() != 1
    {
        return Err("class path or receiver not unique");
    }
    let expected = format!("public final class {}", u.receiver);
    if !target.top.values().any(|s| {
        s.split_once('{')
            .is_some_and(|(header, _)| header.trim() == expected)
    }) || !u.site.expression.ends_with("()")
    {
        return Err("requires final owner and exact zero-argument signature");
    }
    Ok("public static zero-argument method in final class on reviewed unnamed-package source path")
}
