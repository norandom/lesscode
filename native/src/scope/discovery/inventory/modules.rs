//! Structural JS/TS module references. Never guess a Node search path or execute a loader.
use super::Component;
use crate::adapters::driver::tree::{parse_clean, position, walk, SgNode};
use serde::Serialize;
use std::collections::BTreeMap;

#[derive(Serialize, Default)]
pub struct Modules {
    pub dependencies: Vec<Edge>,
    pub gaps: Vec<String>,
    pub copies: Vec<String>,
}

#[derive(Serialize)]
pub struct Edge {
    pub line: usize,
    pub column: usize,
    pub kind: &'static str,
    pub request: String,
    pub target: Option<String>,
}

type Files = BTreeMap<String, Component>;

fn target(path: &str, request: &str, files: &Files) -> Option<String> {
    if !request.starts_with("./") && !request.starts_with("../") {
        return None;
    }
    let mut parts: Vec<_> = path.split('/').collect();
    parts.pop();
    for piece in request.split('/') {
        match piece {
            ".." => {
                parts.pop()?;
            }
            "." => (),
            "" => return None,
            part => parts.push(part),
        }
    }
    let file = parts.join("/");
    if path.ends_with(".ts") && std::path::Path::new(&file).extension().is_none() {
        let config = files[path]
            .context
            .iter()
            .find(|f| f.ends_with("tsconfig.json"))?;
        let ts: serde_json::Value = serde_json::from_slice(&files[config].bytes).ok()?;
        let opts = &ts["compilerOptions"];
        if ts.get("extends").is_some()
            || opts["module"] != "commonjs"
            || [
                "paths",
                "baseUrl",
                "rootDirs",
                "moduleResolution",
                "moduleSuffixes",
                "allowJs",
            ]
            .iter()
            .any(|k| opts.get(k).is_some())
        {
            return None;
        }
        let options = [
            "",
            ".ts",
            ".tsx",
            ".d.ts",
            ".js",
            ".jsx",
            "/package.json",
            "/index.ts",
            "/index.js",
            "/index.tsx",
            "/index.d.ts",
            "/index.jsx",
        ];
        let hits: Vec<_> = options
            .iter()
            .map(|s| format!("{file}{s}"))
            .filter(|f| files.contains_key(f))
            .collect();
        let candidate = format!("{file}.ts");
        return (hits.len() == 1 && hits[0] == candidate).then_some(candidate);
    }
    files.contains_key(&file).then_some(file)
}

fn edge(node: &SgNode, path: &str, files: &Files) -> Option<Edge> {
    let (line, column, _, _) = position(node);
    let kind = node.kind();
    let (relation, request) = match kind.as_ref() {
        "import_statement" | "export_statement" => {
            let source = node.field("source")?;
            let relation = if kind == "export_statement" {
                "re-export"
            } else if let Some(clause) = node.children().find(|c| c.kind() == "import_clause") {
                if clause.children().any(|c| c.kind() == "identifier") {
                    "default"
                } else if clause.children().any(|c| c.kind() == "namespace_import") {
                    "namespace"
                } else {
                    "named"
                }
            } else {
                "side-effect"
            };
            (relation, source.text().into_owned())
        }
        "call_expression" => {
            let name = node.field("function")?;
            let relation = match name.text().as_ref() {
                "require" => "require",
                "import" => "dynamic",
                _ => return None,
            };
            let args = node.field("arguments")?;
            let arg = args.children().find(|c| c.is_named())?;
            if arg.kind() != "string" {
                return Some(Edge {
                    line,
                    column,
                    kind: "computed",
                    request: arg.text().into_owned(),
                    target: None,
                });
            }
            (relation, arg.text().into_owned())
        }
        _ => return None,
    };
    let request = request.trim_matches(['\'', '"']).to_string();
    Some(Edge {
        line,
        column,
        kind: relation,
        target: target(path, &request, files),
        request,
    })
}

fn inspect(path: &str, file: &Component, files: &Files) -> Result<Modules, String> {
    let mut info = Modules::default();
    let text = std::str::from_utf8(&file.bytes).map_err(|e| format!("{path}: {e}"))?;
    let tree = parse_clean(path, text, file.language.unwrap())?;
    let root = tree.root();
    for node in walk(&root) {
        if file.module.as_deref() == Some("commonjs")
            && matches!(
                node.kind().as_ref(),
                "import_statement" | "export_statement"
            )
            && file.language == Some("javascript")
        {
            info.gaps.push(format!(
                "{path}:{}: static module syntax in CommonJS",
                position(&node).0
            ));
        }
        if let Some(link) = edge(&node, path, files) {
            if link.target.is_none() {
                info.gaps.push(format!(
                    "{path}:{}: unresolved {} dependency {}",
                    link.line, link.kind, link.request
                ));
            }
            info.dependencies.push(link);
        }
    }
    if root.children().all(|n| {
        matches!(
            n.kind().as_ref(),
            "import_statement" | "comment" | "hash_bang_line"
        )
    }) {
        info.gaps
            .push(format!("{path}: no executable body beyond imports"));
    }
    if file.dialect == "node-entry" {
        launcher(path, file, files, &mut info);
    }
    Ok(info)
}

fn launcher(path: &str, file: &Component, files: &Files, info: &mut Modules) {
    let Some(owner) = file
        .context
        .iter()
        .find(|name| name.ends_with("package.json"))
    else {
        info.gaps
            .push(format!("{path}: no package owns the launcher"));
        return;
    };
    let prefix = owner.strip_suffix("package.json").unwrap();
    let pkg = files[owner].targets.as_ref().unwrap();
    let bins = &pkg["bin"];
    let mut destinations = Vec::new();
    if let Some(bin) = bins.as_str() {
        destinations.push(bin);
    }
    if let Some(map) = bins.as_object() {
        destinations.extend(map.values().filter_map(|v| v.as_str()));
    }
    for bin in destinations {
        let dest = format!("{prefix}{}", bin.strip_prefix("./").unwrap_or(bin));
        match files.get(&dest) {
            Some(other) if other.sha256 == file.sha256 => {
                info.copies.push(dest.clone());
                for link in &info.dependencies {
                    if target(&dest, &link.request, files).is_none() {
                        info.gaps.push(format!(
                            "{dest}:{}: missing launcher dependency {}",
                            link.line, link.request
                        ));
                    }
                }
            }
            Some(_) => info.gaps.push(format!(
                "{dest}: launcher bytes differ, verify transformation"
            )),
            None => info.gaps.push(format!("{dest}: missing declared launcher")),
        }
    }
    if info.copies.is_empty() {
        info.gaps.push(format!("{path}: no verified bin mapping"));
    }
}

/// The index is immutable while resolving edges, so traversal order cannot change a decision.
pub(super) fn collect(files: &mut Files) {
    let mut found = BTreeMap::new();
    for (path, file) in files.iter() {
        if matches!(file.language, Some("javascript" | "typescript")) {
            let info = inspect(path, file, files).unwrap_or_else(|e| Modules {
                gaps: vec![e],
                ..Default::default()
            });
            found.insert(path.clone(), info);
        }
    }
    for (path, info) in found {
        let file = files.get_mut(&path).unwrap();
        if let Some(reason) = info.gaps.first() {
            if file.conflict.is_none() {
                file.conflict = Some(reason.clone());
            }
            for op in ["analysis", "measurement", "mutation"] {
                file.operations[op] = "partial".into();
            }
            file.operations["reason"] = file.conflict.clone().into();
        }
        file.modules = Some(info);
    }
}
