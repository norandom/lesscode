// RD6. Static review leads only. No imports are executed.
use lesscode_core::adapters::driver::tree::*;
use serde_json::{json, Value};
use std::{collections::BTreeMap, fs};

type Files = BTreeMap<String, String>;

fn add(files: &mut Files, path: &str, text: String) -> bool {
    let path = path.strip_prefix("src/").unwrap_or(path);
    files.insert(path.into(), text).is_none()
}

fn absolute(path: &str, module: &str) -> Option<String> {
    let rest = module.trim_start_matches('.');
    let depth = module.len() - rest.len();
    let mut parts = Vec::new();
    if depth > 0 {
        parts = path.split('/').collect();
        parts.truncate(parts.len().checked_sub(depth)?);
    }
    parts.extend(rest.split('.').filter(|s| !s.is_empty()));
    Some(parts.join("/"))
}

// Accept repeated imports of the same top-level package, keeping both lines.
fn imports(root: &SgNode, path: &str, local: &str) -> Option<(String, Vec<usize>)> {
    let mut found = BTreeMap::<String, Vec<usize>>::new();
    for node in root.named_children() {
        let from = match node.kind().as_ref() {
            "import_statement" => None,
            "import_from_statement" => Some(node.field("module_name")?),
            _ => continue,
        };
        for item in node.named_children() {
            if from.as_ref().is_some_and(|m| m.range() == item.range()) {
                continue;
            }
            let (original, alias) = match item.kind().as_ref() {
                "dotted_name" => (item.text().into_owned(), None),
                "aliased_import" => (
                    item.field("name")?.text().into_owned(),
                    Some(item.field("alias")?.text().into_owned()),
                ),
                "comment" => continue,
                _ => return None,
            };
            let first = original.split('.').next()?;
            if alias.as_deref().unwrap_or(first) != local {
                continue;
            }
            let target = if let Some(module) = &from {
                format!("{}/{}", absolute(path, &module.text())?, original)
            } else if alias.is_some() {
                original.replace('.', "/")
            } else {
                first.to_owned()
            };
            found.entry(target).or_default().push(position(&node).0);
        }
    }
    if found.len() != 1 {
        return None;
    }
    found.pop_first()
}

// Deliberately conservative for the tested binding forms, not a scope engine.
fn conflict(root: &SgNode, local: &str) -> bool {
    walk(root).iter().any(|n| match n.kind().as_ref() {
        "wildcard_import" => true,
        "parameters" => walk(n)
            .iter()
            .any(|v| v.kind() == "identifier" && v.text() == local),
        "assignment" | "augmented_assignment" => n
            .field("left")
            .is_some_and(|lhs| lhs.text() == local || lhs.text().starts_with(&format!("{local}."))),
        _ => false,
    })
}

fn module_file(files: &Files, module: &str) -> Option<String> {
    let paths = [format!("{module}.py"), format!("{module}/__init__.py")];
    let mut hits = paths.into_iter().filter(|p| files.contains_key(p));
    let path = hits.next()?;
    hits.next().is_none().then_some(path)
}

fn link(files: &Files, path: &str, line: usize, spelling: &str) -> Option<Value> {
    let caller = parse_clean(path, files.get(path)?, "python").ok()?;
    let root = caller.root();
    let sites = walk(&root)
        .into_iter()
        .filter(|n| {
            n.kind() == "call"
                && position(n).0 == line
                && n.field("function").is_some_and(|f| f.text() == spelling)
        })
        .count();
    let (local, name) = spelling.split_once('.')?;
    if sites != 1 || name.contains('.') || conflict(&root, local) {
        return None;
    }
    let (module, lines) = imports(&root, path, local)?;
    if lines.iter().any(|i| *i >= line) {
        return None;
    }
    let mut file = module_file(files, &module)?;
    let mut export = None;
    let mut target = name.to_string();
    if file.ends_with("/__init__.py") {
        let tree = parse_clean(&file, files.get(&file)?, "python").ok()?;
        if conflict(&tree.root(), name) {
            return None;
        }
        let (origin, at) = imports(&tree.root(), &file, name)?;
        let (base, symbol) = origin.rsplit_once('/')?;
        export = Some(json!([file, at]));
        file = module_file(files, base)?;
        target = symbol.into();
    }
    let tree = parse_clean(&file, files.get(&file)?, "python").ok()?;
    let root = tree.root();
    if conflict(&root, &target) {
        return None;
    }
    let defs: Vec<_> = root
        .named_children()
        .filter(|n| {
            n.kind() == "function_definition" && n.field("name").is_some_and(|f| f.text() == target)
        })
        .map(|n| position(&n).0)
        .collect();
    if defs.len() != 1 {
        return None;
    }
    Some(json!({"imports":lines,"export":export,"definition":[file,defs[0],target]}))
}

fn main() {
    let rows = fs::read_to_string("/research/rd112/roots.jsonl").unwrap();
    for repo in ["click", "itsdangerous", "werkzeug"] {
        let mut files = Files::new();
        for row in fs::read_to_string(format!("/lab/{repo}.tree"))
            .unwrap()
            .lines()
        {
            let path = row.split_once('\t').unwrap().1;
            assert!(add(
                &mut files,
                path,
                fs::read_to_string(format!("/lab/{repo}/{path}")).unwrap()
            ));
        }
        for row in rows.lines() {
            let r: Value = serde_json::from_str(row).unwrap();
            if r[0] != repo || r[7] != "unresolved" {
                continue;
            }
            let result = link(
                &files,
                r[1].as_str().unwrap(),
                r[2].as_u64().unwrap() as usize,
                r[3].as_str().unwrap(),
            );
            println!("{}", json!([repo, r[1], r[2], r[3], result]));
        }
        if repo == "click" {
            println!(
                "{}",
                json!([
                    "extra",
                    "tests/test_utils.py",
                    16,
                    "click.echo",
                    link(&files, "tests/test_utils.py", 16, "click.echo")
                ])
            );
        }
    }
    controls();
}

fn controls() {
    for case in [
        "plain",
        "shadow",
        "assignment",
        "competing",
        "wildcard",
        "export_rebound",
        "missing",
        "collision",
        "patched",
        "duplicate_root",
    ] {
        let mut files = Files::new();
        add(&mut files, "pkg/utils.py", "def f():\n    pass\n".into());
        let mut export = "from .utils import f as f\n".to_string();
        let mut caller = "import pkg as p\n".to_string();
        let mut param = "";
        match case {
            "shadow" => param = "p",
            "assignment" => caller.push_str("p = other\n"),
            "competing" => caller.push_str("import other as p\n"),
            "wildcard" => caller.push_str("from other import *\n"),
            "export_rebound" => export.push_str("f = other\n"),
            "missing" => export.clear(),
            "collision" => {
                add(&mut files, "pkg.py", "def f(): pass\n".into());
            }
            "patched" => caller.push_str("p.f = other\n"),
            "duplicate_root" => {
                let accepted = add(&mut files, "src/pkg/utils.py", String::new());
                println!("{}", json!([case, accepted]));
                continue;
            }
            _ => {}
        }
        add(&mut files, "pkg/__init__.py", export);
        caller.push_str(&format!("def entry({param}):\n    p.f()\n"));
        let line = caller.lines().count();
        add(&mut files, "caller.py", caller);
        println!("{}", json!([case, link(&files, "caller.py", line, "p.f")]));
    }
}
