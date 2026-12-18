use super::*;
use std::collections::BTreeMap;

fn listing(dir: &Path, depth: usize, files: &mut Vec<PathBuf>) -> Result<(), String> {
    if depth > 16 {
        return Err("inventory depth exceeds 16".into());
    }
    for entry in fs::read_dir(dir).map_err(|e| e.to_string())? {
        let entry = entry.map_err(|e| e.to_string())?;
        let kind = entry.file_type().map_err(|e| e.to_string())?;
        if kind.is_dir() {
            listing(&entry.path(), depth + 1, files)?;
        } else if kind.is_file() {
            if files.len() == 256 {
                return Err("inventory exceeds 256 files".into());
            }
            files.push(entry.path());
        } else {
            return Err(format!("unreviewed path {}", entry.path().display()));
        }
    }
    Ok(())
}

fn detail(root: &Path, path: &Path) -> Result<Value, String> {
    let relative = path.strip_prefix(root).unwrap();
    let name = relative.to_string_lossy();
    let bytes = fs::read(path).map_err(|e| e.to_string())?;
    let role = if relative.starts_with("dist") {
        "generated"
    } else if relative
        .components()
        .any(|c| matches!(c.as_os_str().to_str(), Some("test" | "tests")))
    {
        "test"
    } else if relative.starts_with("scripts") || name.ends_with(".config.js") {
        "tool"
    } else if name.ends_with("package.json") {
        "package"
    } else if relative.starts_with("src") {
        "source"
    } else {
        "other"
    };
    let mut row = json!({"role":role,"sha256":digest(&bytes)});
    if path.file_name().unwrap() == "package.json" {
        let p: Value = serde_json::from_slice(&bytes).map_err(|e| format!("{name}: {e}"))?;
        row["bin"] = p["bin"].clone();
        row["type"] = p["type"].clone();
    }
    if !matches!(
        path.extension().and_then(|s| s.to_str()),
        Some("js" | "cjs" | "mjs" | "jsx")
    ) && !bytes.starts_with(b"#!/usr/bin/env node")
    {
        return Ok(row);
    }
    let text = std::str::from_utf8(&bytes).map_err(|e| e.to_string())?;
    let (owner, pkg) = package(root, path)?;
    row["owner"] = json!(pkg
        .is_object()
        .then(|| owner.strip_prefix(root).unwrap().join("package.json")));
    row["mode"] = json!(mode(path, &pkg)?);
    row["sites"] = collect_sites(root, path, &name, text)?;
    Ok(row)
}

fn collect_sites(root: &Path, path: &Path, name: &str, text: &str) -> Result<Value, String> {
    let parsed = tree::parse_clean(name, text, "javascript")?;
    let mut sites = Vec::new();
    for n in tree::walk(&parsed.root()) {
        let (line, col, _, _) = tree::position(&n);
        let kind = n.kind();
        let value = match kind.as_ref() {
            "import_statement" | "export_statement" => {
                if let Some(s) = n.field("source") {
                    let raw = s.text();
                    let req = &raw[1..raw.len() - 1];
                    let target = resolve(root, path, req);
                    json!({"request":req,"candidate":target.as_ref().map(|p|p.strip_prefix(root).unwrap())})
                } else {
                    json!({"local":true})
                }
            }
            "function_declaration" => {
                json!({"declares":n.field("name").map(|s|s.text().into_owned())})
            }
            "call_expression" => {
                json!({"callee":n.field("function").map(|s|s.text().into_owned())})
            }
            "assignment_expression" | "update_expression" => json!({"write":n.text()}),
            _ => continue,
        };
        sites.push(json!([line, col, kind, value]));
    }
    Ok(json!(sites))
}

pub(in crate::cli_deconvolute) fn inventory(path: &Path) -> Result<Value, String> {
    let root = path.canonicalize().map_err(|e| e.to_string())?;
    for parent in root.ancestors().skip(1) {
        if parent
            .join("package.json")
            .try_exists()
            .map_err(|e| e.to_string())?
        {
            return Err("review omits parent package.json".into());
        }
    }
    let mut paths = Vec::new();
    listing(&root, 0, &mut paths)?;
    paths.sort();
    let mut files = BTreeMap::new();
    let mut portable = std::collections::BTreeSet::new();
    for path in paths {
        let relative = path
            .strip_prefix(&root)
            .unwrap()
            .to_str()
            .ok_or("invalid path")?;
        if relative.contains(['\\', ':']) || !portable.insert(relative.to_ascii_lowercase()) {
            return Err(format!("ambiguous portable path: {relative}"));
        }
        files.insert(
            path.strip_prefix(&root).unwrap().to_path_buf(),
            detail(&root, &path)?,
        );
    }
    let pack = embedded("javascript").map_err(|e| e.to_string())?;
    let data = json!({"files":files,"pack":pack.digest,"grammar":"tree-sitter-javascript@0.25.0",
                    "limits":[16,256],"complete":false,"review_required":true});
    Ok(json!({"inventory":data,"snapshot":digest(data.to_string().as_bytes())}))
}

pub(super) fn reviewed_root() -> Result<PathBuf, String> {
    match (
        std::env::var_os("TRIAL_ROOT"),
        std::env::var_os("TRIAL_SNAPSHOT"),
    ) {
        (Some(dir), Some(key)) => {
            let root = Path::new(&dir).canonicalize().map_err(|e| e.to_string())?;
            if inventory(&root)?["snapshot"].as_str() != key.to_str() {
                return Err("stale JavaScript review".into());
            }
            Ok(root)
        }
        _ => Err("incomplete JavaScript review".into()),
    }
}
