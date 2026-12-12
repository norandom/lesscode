// Additional RD7 vetoes. Use only for a proposed imported name.
fn contested(root: &SgNode, name: &str) -> bool {
    walk(root).iter().any(|node| match node.kind().as_ref() {
        "function_definition" | "class_definition" => {
            node.field("name").is_some_and(|id| id.text() == name)
        }
        "import_statement" | "import_from_statement"
            if node.parent().is_some_and(|p| p.kind() != "module") =>
        {
            mentions(node, name)
        }
        _ => false,
    })
}

fn mentions(root: &SgNode, name: &str) -> bool {
    walk(root).iter().any(|node| {
        node.kind() == "wildcard_import" || node.kind() == "identifier" && node.text() == name
    })
}

fn check_parent(files: &Files, module: &str) -> Option<()> {
    if let Some((parent, child)) = module.rsplit_once('/') {
        let path = module_file(files, parent)?;
        if !path.ends_with("/__init__.py") {
            return None;
        }
        let tree = parse_clean(&path, files.get(&path)?, "python").ok()?;
        if mentions(&tree.root(), child) {
            return None;
        }
    }
    Some(())
}
