//! Bounded, read-only JS selection for a disposable CLI build.
#[path = "inventory.rs"]
pub(super) mod inventory;
use super::{emit_json, normalize_lang, DeconvoluteCommand as Cmd};
use crate::adapters::driver::{registry::embedded, tree};
use crate::specimen_runner::sha256_hex_bytes as digest;
use serde_json::{json, Value};
use std::fs;
use std::path::{Component, Path, PathBuf};

fn inside(root: &Path, path: &Path) -> Result<PathBuf, String> {
    let path = path
        .canonicalize()
        .map_err(|e| format!("{}: {e}", path.display()))?;
    if !path.starts_with(root) {
        return Err(format!("{} outside selected root", path.display()));
    }
    Ok(path)
}

fn package(root: &Path, file: &Path) -> Result<(PathBuf, Value), String> {
    for dir in file.ancestors().skip(1).take(16) {
        let path = dir.join("package.json");
        if path.try_exists().map_err(|e| e.to_string())? {
            let bytes = fs::read(inside(root, &path)?).map_err(|e| e.to_string())?;
            let data: Value =
                serde_json::from_slice(&bytes).map_err(|e| format!("{}: {e}", path.display()))?;
            if !data.is_object() {
                return Err(format!("{}: invalid package", path.display()));
            }
            return Ok((dir.into(), data));
        }
        if dir == root {
            return Ok((dir.into(), Value::Null));
        }
    }
    Err(format!("{}: package search truncated", file.display()))
}

fn mode(file: &Path, pkg: &Value) -> Result<&'static str, String> {
    match file.extension().and_then(|v| v.to_str()) {
        Some("mjs") => Ok("module"),
        Some("cjs") => Ok("commonjs"),
        Some("js" | "jsx") | None => match pkg.get("type") {
            None => Ok("unspecified"),
            Some(v) if v == "module" => Ok("module"),
            Some(v) if v == "commonjs" => Ok("commonjs"),
            _ => Err(format!("{}: unknown package type", file.display())),
        },
        _ => Err(format!(
            "{}: conflicting JavaScript source extension",
            file.display()
        )),
    }
}

fn copies(
    root: &Path,
    dir: &Path,
    pkg: &Value,
    file: &Path,
    text: &str,
    request: &str,
) -> Result<Vec<Value>, String> {
    let bins: Vec<&Value> = match pkg.get("bin") {
        None => vec![],
        Some(v @ Value::String(_)) => vec![v],
        Some(Value::Object(map)) if map.len() <= 32 => map.values().collect(),
        _ => return Err("invalid or oversized bin mapping".into()),
    };
    let mut result = Vec::new();
    for bin in bins {
        let path = Path::new(bin.as_str().ok_or("invalid bin")?);
        if path
            .components()
            .any(|c| !matches!(c, Component::Normal(_) | Component::CurDir))
        {
            return Err("bin outside package".into());
        }
        let dest = dir.join(path);
        if !dest.try_exists().map_err(|e| e.to_string())? {
            result.push(json!({"path":bin,"relation":"missing"}));
            continue;
        }
        result.push(bin_info(root, &dest, bin, file, text, request)?);
    }
    Ok(result)
}

fn bin_info(
    root: &Path,
    dest: &Path,
    bin: &Value,
    file: &Path,
    text: &str,
    request: &str,
) -> Result<Value, String> {
    let dest = inside(root, dest)?;
    let bytes = fs::read(&dest).map_err(|e| e.to_string())?;
    let relation = if file == dest {
        "declared"
    } else if bytes == text.as_bytes() {
        "same bytes"
    } else {
        "different bytes"
    };
    let (owner, context) = package(root, &dest)?;
    let mut item = json!({"path":bin, "relation":relation, "sha256":digest(&bytes),
            "mode":mode(&dest, &context)?, "context":owner.strip_prefix(root).unwrap()});
    if relation != "different bytes" && (request.starts_with("./") || request.starts_with("../")) {
        let target = dest.parent().unwrap().join(request);
        item["target"] = if target.try_exists().map_err(|e| e.to_string())? {
            let target = inside(root, &target)?;
            json!({"file":target.strip_prefix(root).unwrap(), "sha256":digest(&fs::read(target).map_err(|e| e.to_string())?)})
        } else {
            json!("missing")
        };
    }
    Ok(item)
}

fn relative(req: &str) -> bool {
    req.starts_with("./") || req.starts_with("../")
}

fn resolve(root: &Path, file: &Path, req: &str) -> Option<PathBuf> {
    if !relative(req) || req.contains('\\') {
        return None;
    }
    inside(root, &file.parent()?.join(req))
        .ok()
        .filter(|p| p.is_file())
}

fn classify(
    root: &Path,
    file: &Path,
    module: &str,
    imports_only: bool,
    node: &tree::SgNode<'_>,
) -> Option<Value> {
    let kind = node.kind();
    let static_esm = matches!(kind.as_ref(), "import_statement" | "export_statement");
    let dynamic =
        kind == "call_expression" && node.field("function").is_some_and(|f| f.kind() == "import");
    let bare =
        kind == "import_statement" && !node.children().any(|child| child.kind() == "import_clause");
    let missing = static_esm
        && node.field("source").is_some_and(|source| {
            let raw = source.text();
            let request = &raw[1..raw.len() - 1];
            relative(request) && resolve(root, file, request).is_none()
        });
    let reason = if static_esm && module == "commonjs" {
        "ES module syntax conflicts with CommonJS"
    } else if missing {
        "missing reviewed dependency"
    } else if bare || dynamic || (imports_only && kind == "import_statement") {
        "unverified module crossing"
    } else {
        return None;
    };
    let (line, column, _, _) = tree::position(node);
    let source = if dynamic {
        node.field("arguments")
            .and_then(|a| a.children().find(|c| c.is_named()))
    } else {
        node.field("source")
    };
    let request = source
        .filter(|s| s.kind() == "string")
        .map(|s| s.text().into_owned());
    let literal = request
        .as_deref()
        .map(|s| &s[1..s.len() - 1])
        .filter(|s| !s.contains('\\'));
    let gap = json!({"reason":reason, "line":line, "column":column, "request":literal});
    Some(gap)
}

fn inspect(root: &Path, path: &Path) -> Result<Option<Value>, String> {
    let file = inside(root, path)?;
    let (dir, pkg) = package(root, &file)?;
    let module = mode(&file, &pkg)?;
    let label = path.to_string_lossy();
    let text = fs::read_to_string(&file).map_err(|e| format!("{label}: {e}"))?;
    let parsed = tree::parse_clean(&label, &text, "javascript")?;
    let imports_only = parsed.root().children().all(|n| {
        matches!(
            n.kind().as_ref(),
            "hash_bang_line" | "import_statement" | "comment"
        )
    });
    let mut gaps = Vec::new();
    for node in tree::walk(&parsed.root()) {
        let Some(mut gap) = classify(root, &file, module, imports_only, &node) else {
            continue;
        };
        if file.extension().is_none() {
            gap["bins"] = json!(copies(
                root,
                &dir,
                &pkg,
                &file,
                &text,
                gap["request"].as_str().unwrap_or("")
            )?);
        }
        gaps.push(gap);
    }
    if file.extension().is_none() && gaps.is_empty() {
        gaps.push(json!({"reason":"extensionless entry requires review"}));
    }
    if gaps.is_empty() {
        return Ok(None);
    }
    Ok(Some(
        json!({"file":path,"sha256":digest(text.as_bytes()),"mode":module,
        "package":pkg.is_object().then(|| dir.join("package.json").strip_prefix(root).unwrap().to_path_buf()),
        "interpreter":text.lines().next().filter(|line| line.starts_with("#!")),"gaps":gaps}),
    ))
}

pub(super) fn check(cmd: &Cmd) -> Result<bool, String> {
    let (lang, _root, files, out) = match cmd {
        Cmd::Analyze {
            lang, source, out, ..
        }
        | Cmd::Mutate {
            lang, source, out, ..
        } => (lang, Path::new("."), vec![source.clone()], out),
        Cmd::MeasureScope {
            lang,
            root,
            file,
            out,
        } => (
            lang,
            root.as_path(),
            file.iter().map(|f| root.join(f)).collect(),
            out,
        ),
        _ => return Ok(false),
    };
    if normalize_lang(lang)? != "javascript" {
        return Ok(false);
    }
    if files.len() > 100 {
        return Err("JavaScript scope exceeds 100 files".into());
    }
    let root = inventory::reviewed_root()?;
    let mut blocked = Vec::new();
    for file in &files {
        if let Some(record) = inspect(&root, file)? {
            blocked.push(record);
        }
    }
    if blocked.is_empty() {
        return Ok(false);
    }
    let pack = embedded("javascript").map_err(|e| e.to_string())?;
    emit_json(
        &json!({"receipt":"entry-review-trial","lang":"javascript","pack_sha256":pack.digest,
        "passed":false,"files":files,"blocked":blocked}),
        out.as_deref(),
    )?;
    Ok(true)
}
