
pub(in crate::cli_deconvolute) fn leads(
    root: &Path,
    lang: &str,
    name: &str,
    review: Option<&str>,
) -> Result<Value, String> {
    let ext = match lang {
        "python" => "py",
        "typescript" => "ts",
        "javascript" => "js",
        "java" => "java",
        "rust" => "rs",
        _ => return Err(format!("missing language {lang}")),
    };
    let mut files = BTreeMap::new();
    let mut sites = vec![];
    let mut candidates = vec![];
    let mut paths = Vec::new();
    listing(root, 0, &mut paths)?;
    paths.sort();
    for path in paths {
        let rel = path.strip_prefix(root).unwrap();
        let file = rel.to_str().ok_or("unsupported file name")?;
        if path.metadata().map_err(|e| e.to_string())?.len() > 1048576 {
            return Err(format!("{file}: byte limit"));
        }
        let bytes = fs::read(&path).map_err(|e| e.to_string())?;
        let role = if path.extension().and_then(|s| s.to_str()) != Some(ext) {
            "unparsed"
        } else if rel.starts_with("observer") {
            "observer"
        } else if rel.components().any(|c| matches!(c.as_os_str().to_str(),Some("test"|"tests"))) {
            "test"
        } else {
            "source"
        };
        files.insert(file.to_owned(), json!([role, digest(&bytes)]));
        if role == "unparsed" {
            continue;
        }
        let parsed = tree::parse_clean(file, std::str::from_utf8(&bytes).map_err(|e| e.to_string())?, lang)?;
        let nodes = tree::walk(&parsed.root());
        if nodes.len() > 100000 {
            return Err(format!("{file}: node limit"));
        }
        for n in nodes {
            let kind = n.kind();
            let class = match kind.as_ref() {
                "function_definition" | "function_declaration" | "method_declaration"
                | "function_item" | "method_definition" => "declaration",
                "call" | "call_expression" | "method_invocation" => "call",
                "import_statement" | "import_from_statement" | "import_declaration"
                | "use_declaration" | "export_statement" => "link",
                "assignment" | "assignment_expression" | "update_expression"
                | "augmented_assignment" | "compound_assignment_expr" => "write",
                "attribute" | "field_access" | "field_expression" | "member_expression"
                | "subscript" | "subscript_expression" | "index_expression" => "access",
                _ => continue,
            };
            let span = tree::position(&n);
            let value = match class {
                "declaration" => n.field("name").map(|x| x.text().into_owned()),
                "call" => n.field("function").or_else(|| n.field("name")).map(|x| x.text().into_owned()),
                _ => Some(n.text().chars().take(128).collect()),
            };
            if class == "declaration" && value.as_deref() == Some(name) {
                candidates.push(json!([file, span]));
            }
            sites.push(json!([file, span, class, kind, value]));
        }
    }
    let data = json!({"root":root,"files":files,"pack":embedded(lang)?.digest,
        "lang":lang,"limits":[16,256,1048576,100000]});
    let snapshot = digest(data.to_string().as_bytes());
    if review.is_some_and(|expected| expected != snapshot) {
        return Err("stale input".into());
    }
    let status = match candidates.len() {
        0 => "absent",
        1 => "candidate",
        _ => "ambiguous",
    };
    Ok(json!({"inventory":data, "snapshot":snapshot, "query":name, "status":status,
             "candidates":candidates,"sites":sites,"complete":false,
             "gaps":["unresolved calls and aliases","effects and runtime identity","role heuristics"]}))
}
