//! Ordinary crate-root file modules with no conditional compilation.
use super::{Proof, SgNode, Use};
pub(super) fn definition(node: &SgNode, parent: &SgNode) -> bool {
    node.kind() == "function_item"
        && parent.kind() == "source_file"
        && node.text().split_whitespace().take(2).eq(["pub", "fn"])
}

pub(super) fn resolve(u: &Use, path: &str) -> Proof {
    let files = &u.inventory.files;
    if !matches!(u.file, "src/lib.rs" | "src/main.rs") || files.contains_key("build.rs") {
        return Err("crate root or build configuration unknown");
    }
    let cargo = files
        .get("Cargo.toml")
        .ok_or("missing crate configuration")?;
    let text = std::str::from_utf8(&cargo.bytes).map_err(|_| "manifest encoding")?;
    let manifest = toml_edit::Document::parse(text).map_err(|_| "unreadable manifest")?;
    if manifest.get("package").is_none()
        || ["features", "workspace", "lib", "bin", "target"]
            .iter()
            .any(|s| manifest.get(s).is_some())
        || manifest["package"].get("build").is_some()
    {
        return Err("conditional or custom crate configuration");
    }
    let m = u.receiver;
    if path != format!("src/{m}.rs")
        || files.contains_key(&format!("src/{m}/mod.rs"))
        || !u.facts.imports(u.at()).any(|s| s == format!("mod {m};"))
        || u.facts.occurrences(m) != 2
    {
        return Err("not a unique direct crate module");
    }
    Ok("unconditional root module and public item, feature-independent source")
}
