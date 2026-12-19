//! Direct static evidence for discovery v2. Indices point into the same snapshot's leads.
//! Preserve the structural graph, including every namesake, even on a unique resolution.
use super::driver::tree::SgNode;
use crate::scope::discovery::{
    inventory::Inventory,
    leads::Call,
    traversal::{Graph, Index, Reference},
};
use serde_json::{json, Value};
use std::collections::{BTreeMap, BTreeSet};

#[path = "java/binding.rs"]
mod java;
#[path = "javascript/binding.rs"]
mod javascript;
#[path = "python/binding.rs"]
mod python;
#[path = "rust/binding.rs"]
mod rust;
#[path = "typescript/binding.rs"]
mod typescript;

type At = (usize, usize);
type Proof = Result<&'static str, &'static str>;
const HELPER: &str = "__lesscode_observe";

mod facts;
use facts::Facts;

struct Use<'a> {
    file: &'a str,
    site: &'a Call,
    name: &'a str,
    receiver: &'a str,
    facts: &'a Facts,
    inventory: &'a Inventory,
}

impl Use<'_> {
    fn at(&self) -> At {
        (self.site.span.0, self.site.span.1)
    }
    fn prove(&self, lang: &str, path: &str, target: &Facts, at: At) -> Proof {
        if !self.facts.hazards.is_empty() || !target.hazards.is_empty() {
            return Err("unsupported scope, configuration or dynamic operation");
        }
        if self.receiver.is_empty()
            || !self
                .receiver
                .chars()
                .all(|c| c.is_ascii_alphanumeric() || c == '_')
        {
            return Err("requires a direct module or class receiver");
        }
        if !target.direct.contains(&at) || target.occurrences(self.name) != 1 {
            return Err("declaration is conditional, hidden, rebound or overloaded");
        }
        match lang {
            "python" => python::resolve(self, path),
            "javascript" => javascript::resolve(self, path),
            "typescript" => typescript::resolve(self, path),
            "java" => java::resolve(self, path, target),
            "rust" => rust::resolve(self, path),
            _ => Err("unsupported adapter"),
        }
    }
}

fn receiver<'a>(site: &'a Call, name: &str, lang: &str) -> &'a str {
    let callee = site.expression.split_once('(').map_or("", |p| p.0.trim());
    let separator = if lang == "rust" { "::" } else { "." };
    callee
        .strip_suffix(name)
        .and_then(|s| s.strip_suffix(separator))
        .unwrap_or("")
}

struct Review<'a> {
    language: &'a str,
    inventory: &'a Inventory,
    index: &'a Index,
    tests: &'a BTreeSet<String>,
    facts: BTreeMap<String, Facts>,
    partial: bool,
}

impl Review<'_> {
    fn binding(&self, r: &Reference) -> Value {
        let file = &r.file;
        let site = &self.index[file].calls[r.call];
        let name = site.name.as_deref().unwrap_or_default();
        let receiver = receiver(site, name, self.language);
        let facts = &self.facts[file];
        let usage = Use {
            file,
            site,
            name,
            receiver,
            facts,
            inventory: self.inventory,
        };
        let mut resolved = Vec::new();
        let mut alternatives = Vec::new();
        for (path, id) in &r.targets {
            let Some(i) = *id else { continue };
            let decl = &self.index[path].functions[i];
            let target = &self.facts[path];
            let proof = if self.partial {
                Err("incomplete reviewed index")
            } else {
                usage.prove(
                    self.language,
                    path,
                    target,
                    (decl.start_line, decl.start_column),
                )
            };
            if proof.is_ok() {
                resolved.push((path, i));
            }
            alternatives.push(
                json!({"definition":[path,i],"configuration":self.inventory.files[path].context,
            "basis":proof.ok(),"gap":proof.err(),"first_hazard":target.hazards.first_key_value()}),
            );
        }
        let chosen = match resolved.as_slice() {
            [one] => Some(one),
            _ => None,
        };
        let shadow = facts.names.get(HELPER).and_then(|v| v.first());
        json!({"use":[file,r.call],"span":site.span,"caller":facts.enclosing.get(&usage.at()),"caller_index":site.caller,
        "test":self.tests.contains(file),"receiver":receiver,"configuration":self.inventory.files[file].context,
        "alternatives":alternatives,"static_target":chosen,"observed_target":Value::Null,
        "first_hazard":facts.hazards.first_key_value(),
        "gap":chosen.is_none().then_some("no unique proven direct binding"),
        "observer":{"reserved":HELPER,"collision":shadow,
        "gap":shadow.map(|_|"helper is shadowed, do not insert")}})
    }
}

pub(crate) fn resolve(
    language: &str,
    inventory: &Inventory,
    index: &Index,
    graph: &Graph,
    tests: &BTreeSet<String>,
    partial: bool,
) -> Result<Vec<Value>, String> {
    let mut facts = BTreeMap::new();
    for path in index.keys() {
        facts.insert(
            path.clone(),
            Facts::collect(path, language, &inventory.files[path].bytes)?,
        );
    }
    let review = Review {
        language,
        inventory,
        index,
        tests,
        facts,
        partial,
    };
    Ok(graph.references.iter().map(|r| review.binding(r)).collect())
}

#[cfg(test)]
mod tests {
    use crate::scope::discovery::{inventory, survey::Search};
    use serde_json::Value;
    use std::fs;

    fn review(lang: &str, files: &[(&str, &str)]) -> Value {
        let root =
            std::env::temp_dir().join(format!("lesscode-binding-{}-{lang}", std::process::id()));
        fs::create_dir(&root).unwrap();
        for (name, source) in files {
            let path = root.join(name);
            fs::create_dir_all(path.parent().unwrap()).unwrap();
            fs::write(path, source).unwrap();
        }
        let inventory = inventory::read(&root, None).unwrap();
        fs::remove_dir_all(&root).unwrap();
        let search = Search {
            language: lang,
            sources: &[],
            tests: &[],
            references: &[],
        };
        let result = search
            .discover(&inventory, files[0].0, "ping", None)
            .unwrap();
        let bindings = result["bindings"].as_array().unwrap();
        assert_eq!(bindings.len(), 1, "{lang} {bindings:?}");
        let b = &bindings[0];
        assert_eq!(b["alternatives"].as_array().unwrap().len(), 2, "{lang} {b}");
        assert_eq!(b["test"], true, "{lang} {b}");
        assert!(b["caller"][0].is_string() && b["observed_target"].is_null());
        b.clone()
    }
    fn check(
        lang: &str,
        a: (&str, &str),
        z: (&str, &str),
        test: &str,
        code: &str,
        config: (&str, &str),
        change: (&str, &str),
    ) {
        let run = |caller: &str| review(lang, &[a, z, (test, caller), config]);
        let b = run(code);
        assert_eq!(b["caller"][0], "test_call");
        assert_eq!(b["static_target"][0], z.0, "{lang} {b}");
        assert!(b["observer"]["gap"].is_null() && b["gap"].is_null());
        let reversed = run(&code.replace(change.0, change.1));
        assert_eq!(reversed["static_target"][0], a.0, "{lang} {reversed}");
        let unknown = run(&code.replace(change.0, "Missing"));
        assert!(
            unknown["static_target"].is_null() && unknown["gap"].is_string(),
            "{lang} {unknown}"
        );
        let shadow = run(&code.replace("test_call", "__lesscode_observe"));
        assert!(
            shadow["observer"]["collision"].is_array() && shadow["observer"]["gap"].is_string()
        );
    }

    #[test]
    fn python() {
        let def = "def ping(): return 1";
        check(
            "python",
            ("early.py", def),
            ("late.py", def),
            "test_use.py",
            "import late as helper\ndef test_call(): return helper.ping()",
            ("pyproject.toml", ""),
            ("late", "early"),
        );
        let b = review(
            "python",
            &[
                ("early.py", def),
                ("late.py", def),
                (
                    "test_use.py",
                    "import late as helper\ndef test_call(helper): return helper.ping()",
                ),
            ],
        );
        assert!(b["static_target"].is_null());
    }
    #[test]
    fn javascript() {
        let def = "export function ping(){return 1}";
        check(
            "javascript",
            ("early.js", def),
            ("late.js", def),
            "use.test.js",
            "import * as helper from './late.js';\nfunction test_call(){return helper.ping()}",
            ("package.json", r#"{"type":"module"}"#),
            ("late", "early"),
        );
    }
    #[test]
    fn typescript() {
        let def = "export function ping(){return 1}";
        let config = (
            "tsconfig.json",
            r#"{"compilerOptions":{"moduleResolution":"bundler","module":"esnext","noEmit":true,"allowImportingTsExtensions":true}}"#,
        );
        let code =
            "import * as helper from './late.ts';\nfunction test_call(){return helper.ping()}";
        check(
            "typescript",
            ("early.ts", def),
            ("late.ts", def),
            "use.test.ts",
            code,
            config,
            ("late", "early"),
        );
        let b = review(
            "typescript",
            &[
                ("early.ts", def),
                ("late.ts", def),
                ("use.test.ts", &code.replace("import ", "import type ")),
                config,
            ],
        );
        assert!(b["static_target"].is_null());
    }
    #[test]
    fn rust() {
        let def = "pub fn ping() -> i32 {1}";
        check(
            "rust",
            ("src/early.rs", def),
            ("src/late.rs", def),
            "src/lib.rs",
            "mod late;\n#[test]\nfn test_call(){late::ping();}",
            ("Cargo.toml", "[package]\nname='example'\nversion='1.0.0'"),
            ("late", "early"),
        );
    }
    #[test]
    fn java() {
        check(
            "java",
            (
                "Early.java",
                "public final class Early {public static int ping(){return 2;}}",
            ),
            (
                "Late.java",
                "public final class Late {public static int ping(){return 1;}}",
            ),
            "UseTest.java",
            "class UseTest {void test_call(){ Late.ping(); }}",
            ("README", ""),
            ("Late", "Early"),
        );
    }
}
