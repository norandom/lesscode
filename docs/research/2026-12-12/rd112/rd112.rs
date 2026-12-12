// Disposable example. Read frozen sources without importing them.
use lesscode_core::{
    adapters::driver::{functions::functions_of, registry::embedded, tree::*},
    metrics::{measure_call_layers, CallSource},
    model::Language,
    scope::SourceSpan,
};
use serde_json::json;
use std::{collections::BTreeMap, fs};

fn inspect(repo: &str, seed: &str, files: BTreeMap<String, String>) {
    assert!(files.len() <= 100);
    let pack = embedded("python").unwrap();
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
    for (path, text) in &files {
        let functions = functions_of(pack, path, text).unwrap();
        let tree = parse_clean(path, text, "python").unwrap();
        for n in walk(&tree.root()) {
            let at = position(&n);
            let mut field = false;
            let name = match n.kind().as_ref() {
                "call" => n.field("function").unwrap().text().into_owned(),
                "attribute" if n.text() == "self.ui_filename" => {
                    field = true;
                    n.text().into_owned()
                }
                _ => continue,
            };
            if !field && name.rsplit('.').next() != Some(seed) {
                continue;
            }
            let owner = functions.iter().rev().find(|f| f.covers((at.0, at.1)));
            let class = ancestors(&n)
                .iter()
                .find(|a| a.kind() == "class_definition")
                .and_then(|a| a.field("name"))
                .map(|a| a.text().into_owned());
            let start = n.range().start;
            let binding = if field {
                let lhs = n.parent().and_then(|p| p.field("left"));
                if lhs.is_some_and(|l| l.range() == n.range()) {
                    "write"
                } else {
                    "possible read"
                }
            } else if let Some(edge) = layers
                .resolved
                .iter()
                .find(|e| e.location.path == *path && e.location.start == start)
            {
                &edge.target
            } else if layers.unresolved.0.contains_key(&format!("{path}:{start}")) {
                "unresolved"
            } else {
                "absent"
            };
            println!(
                "{}",
                json!([
                    repo,
                    path,
                    at.0,
                    name,
                    class,
                    owner.map(|o| &o.name),
                    owner.map(|o| o.start_line),
                    binding
                ])
            );
        }
    }
}

fn main() {
    for (repo, seed) in [
        ("click", "format_filename"),
        ("itsdangerous", "base64_decode"),
        ("werkzeug", "get_host"),
    ] {
        let manifest = fs::read_to_string(format!("/lab/{repo}.tree")).unwrap();
        let files = manifest
            .lines()
            .map(|line| {
                let path = line.split_once('\t').unwrap().1;
                let text = fs::read_to_string(format!("/lab/{repo}/{path}")).unwrap();
                (path.to_owned(), text)
            })
            .collect();
        inspect(repo, seed, files);
    }
    let control = [
        ("helper.py", "def target():\n    pass\n"),
        ("other.py", "def target():\n    pass\n"),
        (
            "direct.py",
            "from helper import target\ndef entry():\n    target()\n",
        ),
        (
            "shadow.py",
            "from helper import target\ndef entry(target):\n    target()\n",
        ),
        (
            "duplicate.py",
            "from helper import target\nfrom other import target\ndef entry():\n    target()\n",
        ),
    ];
    inspect(
        "controls",
        "target",
        control.map(|(p, t)| (p.into(), t.into())).into(),
    );
}
