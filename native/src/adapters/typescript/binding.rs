//! TypeScript source binding in the explicit bundler, no-emit subset.
use super::{javascript, Proof, Use};
use serde_json::Value;

pub(super) fn resolve(u: &Use, path: &str) -> Proof {
    let files = &u.inventory.files;
    let configs = |p: &str| {
        files[p]
            .context
            .iter()
            .filter(|s| s.ends_with("tsconfig.json"))
            .cloned()
            .collect::<Vec<_>>()
    };
    let config = configs(u.file);
    let [single] = config.as_slice() else {
        return Err("need one reviewed tsconfig");
    };
    if config != configs(path) || !path.ends_with(".ts") || path.ends_with(".d.ts") {
        return Err("different project or declaration-only target");
    }
    let root: Value =
        serde_json::from_slice(&files[single].bytes).map_err(|_| "unreadable tsconfig")?;
    let opts = &root["compilerOptions"];
    if root.get("extends").is_some()
        || root.get("references").is_some()
        || opts["moduleResolution"] != "bundler"
        || opts["allowImportingTsExtensions"] != true
        || opts["noEmit"] != true
        || opts["module"] != "esnext"
        || [
            "paths",
            "rootDirs",
            "baseUrl",
            "moduleSuffixes",
            "noResolve",
        ]
        .iter()
        .any(|k| opts.get(k).is_some())
    {
        return Err("compiler options outside explicit source resolution");
    }
    javascript::namespace(u, path)?;
    Ok("bundler noEmit value import with explicit source extension, emit unverified")
}
