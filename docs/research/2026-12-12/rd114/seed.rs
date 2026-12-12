include!("links.inc");
use lesscode_core::{
    adapters::driver::{functions::functions_of, registry::embedded},
    metrics::{measure_call_layers, CallSource},
    model::Language,
    scope::SourceSpan,
};
use std::collections::BTreeSet;

fn main() {
    let args: Vec<_> = std::env::args().skip(1).collect();
    let [repo, source, seed] = args.as_slice() else {
        panic!("tree file seed")
    };
    let mut files = Files::new();
    let manifest = fs::read_to_string(format!("/lab/{repo}.tree")).unwrap();
    for row in manifest.lines() {
        let path = row.split_once('\t').unwrap().1;
        let text = fs::read_to_string(format!("/lab/{repo}/{path}")).unwrap();
        assert!(add(&mut files, path, text));
    }
    assert!(files.len() <= 100);
    let pack = embedded("python").unwrap();
    let tree = parse_clean(source, &files[source], "python").unwrap();
    let defs: Vec<_> = walk(&tree.root())
        .into_iter()
        .filter(|n| {
            n.kind() == "function_definition"
                && n.field("name").is_some_and(|id| id.text() == *seed)
        })
        .collect();
    if defs.len() != 1 {
        eprintln!("{} declarations for {seed}", defs.len());
        std::process::exit(2);
    }
    let def = &defs[0];
    let start = position(def).0;
    let id = format!("{source}:{}", def.range().start);
    let sources: Vec<_> = files
        .iter()
        .map(|(path, text)| CallSource {
            path,
            source: text.as_bytes(),
            language: Language::Python,
        })
        .collect();
    let spans: Vec<_> = files
        .iter()
        .map(|(path, text)| SourceSpan {
            path: path.clone(),
            start: 0,
            end: text.len(),
        })
        .collect();
    let layers = measure_call_layers(&sources, &spans, &spans, repo, Language::Python);
    let mut callers = BTreeSet::new();
    let mut attrs = BTreeSet::new();
    let mut uses = vec![];
    let mut reads = vec![];
    let mut rows = vec![];
    for (path, text) in &files {
        let tree = parse_clean(path, text, "python").unwrap();
        let root = tree.root();
        if path.ends_with("/__init__.py") {
            if let Some((origin, lines)) = imports(&root, path, seed) {
                rows.push(json!(["export?", path, lines, origin]));
            }
        }
        let funcs = functions_of(pack, path, text).unwrap();
        for n in walk(&root) {
            let at = position(&n);
            if n.kind() == "attribute" {
                reads.push((n.text().into_owned(), path, at.0));
            }
            if n.kind() != "call" {
                continue;
            }
            let name = n.field("function").unwrap().text().into_owned();
            let last = name.rsplit('.').next().unwrap();
            let func = funcs.iter().rev().find(|f| f.covers((at.0, at.1)));
            if path.starts_with("tests/") {
                uses.push((last.to_owned(), path, at.0));
            }
            let outgoing = path == source && def.range().contains(&n.range().start);
            let resolved = layers
                .resolved
                .iter()
                .find(|e| e.location.path == *path && e.location.start == n.range().start)
                .map(|e| e.target.as_str());
            if outgoing {
                rows.push(json!(["outgoing", path, at.0, name, resolved]));
            }
            if last != seed && resolved != Some(&id) {
                continue;
            }
            let evidence = if resolved.is_none() && name.contains('.') {
                link(&files, path, at.0, &name)
            } else {
                None
            };
            let matches = resolved == Some(&id)
                || evidence
                    .as_ref()
                    .is_some_and(|v| v["definition"] == json!([source, start, seed]));
            let status = if matches {
                "incoming"
            } else {
                "other or unknown"
            };
            let owner = func.map(|f| f.name.as_str());
            let class = ancestors(&n)
                .iter()
                .find(|p| p.kind() == "class_definition")
                .and_then(|p| p.field("name"))
                .map(|p| p.text().into_owned());
            rows.push(json!([
                status, path, at.0, name, class, owner, resolved, evidence
            ]));
            if !matches {
                continue;
            }
            if let Some(f) = owner {
                callers.insert(f.to_owned());
            }
            if let Some(lhs) = n
                .parent()
                .filter(|p| p.kind() == "assignment")
                .and_then(|p| p.field("left"))
            {
                let lhs = lhs.text().into_owned();
                rows.push(json!(["assignment", path, at.0, lhs]));
                if lhs.contains('.') {
                    attrs.insert(lhs);
                }
            }
        }
    }
    for (name, path, line) in uses {
        if callers.contains(&name) {
            rows.push(json!(["test lead", path, line, name]));
        }
    }
    for (name, path, line) in reads {
        if attrs.contains(&name) {
            rows.push(json!(["field mention", path, line, name]));
        }
    }
    println!(
        "{}",
        json!({"seed":id,"files":files.len(),"evidence":rows,
        "complete":false,"unknowns":["indirect tests","receiver identity","external calls"]})
    );
}
