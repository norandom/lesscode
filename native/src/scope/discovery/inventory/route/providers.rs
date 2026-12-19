//! Follow only explicit local edges in the selected build layout.
use super::*;
impl Route {
    fn add(&mut self, src: &str, dest: String, test: bool) -> R<String> {
        self.edges.insert((src.into(), dest.clone()));
        if test {
            self.tests.insert(dest.clone());
        } else {
            self.sources.insert(dest.clone());
        }
        fail(
            self.edges.len() <= MAX_EDGES && self.sources.len() + self.tests.len() <= MAX_FILES,
            "route limit",
        )?;
        Ok(dest)
    }
    pub(super) fn python(&mut self, f: &Files, test: &str, t: &SgRoot, ctor: &str) -> R<String> {
        let alias = ctor.split('.').next().ok_or("missing alias")?;
        let package = one(
            statements(t, "import_statement")
                .into_iter()
                .filter_map(|s| {
                    Some(
                        s.strip_prefix("import ")?
                            .strip_suffix(&format!(" as {alias}"))?
                            .to_string(),
                    )
                })
                .collect(),
            "package",
        )?;
        let init = self.add(test, format!("{package}/__init__.py"), false)?;
        let mut matched = vec![];
        let mut done = Set::new();
        while let Some(p) = self.sources.difference(&done).next().cloned() {
            done.insert(p.clone());
            let tree = parse(f, &p, "python")?;
            for s in statements(&tree, "import_from_statement") {
                if let Some(rel) = s.strip_prefix("from .") {
                    let m = rel.split_whitespace().next().ok_or("no module")?;
                    fail(
                        !m.contains('.') && (p != init || rel.ends_with(" import *")),
                        "unsupported re-export",
                    )?;
                    self.add(&p, format!("{package}/{m}.py"), false)?;
                }
            }
            if self.edges.contains(&(init.clone(), p.clone()))
                && nodes(&tree, &["class_definition"])
                    .iter()
                    .any(|n| name(n) == self.owner)
            {
                fail(
                    statements(&tree, "assignment").iter().any(|a| {
                        a.starts_with("__all__") && a.split(['\'', '"']).any(|v| v == self.owner)
                    }),
                    "class not exported",
                )?;
                matched.push(p)
            }
        }
        one(matched, "export")
    }
    pub(super) fn scripts(&mut self, f: &Files, test: &str, l: &str, ctor: &str) -> R<String> {
        let pkg: serde_json::Value =
            serde_json::from_str(text(f, "package.json")?).map_err(|e| e.to_string())?;
        // The inventory reports unresolved imports before reading external test
        // dependencies. Only manifest-declared packages can clear that gap.
        let file = &f[test];
        let modules = file.modules.as_ref().ok_or("missing test module")?;
        if let Some(reason) = &file.conflict {
            fail(
                modules.gaps.first() == Some(reason)
                    && modules.gaps.iter().all(|gap| gap.contains(": unresolved ")),
                reason,
            )?;
        }
        let ts = l == "typescript";
        fail(ts || pkg["type"] == "module", "module type")?;
        let prefix = if ts {
            format!(
                "import * as {} from ",
                ctor.split('.').next().ok_or("missing alias")?
            )
        } else {
            format!("import {ctor} from ")
        };
        self.script_edges(f, test, &pkg)?;
        let resolve = |p: &str, prefix: &str| -> R<String> {
            let tree = parse(f, p, l)?;
            let edges = &f[p].modules.as_ref().ok_or("no modules")?.dependencies;
            let n = one(
                nodes(&tree, &["import_statement", "export_statement"])
                    .into_iter()
                    .filter(|n| n.text().starts_with(prefix))
                    .collect(),
                "value import",
            )?;
            one(
                edges
                    .iter()
                    .filter(|e| e.line == position(&n).0 && e.column == position(&n).1)
                    .filter_map(|e| e.target.clone())
                    .collect(),
                "local edge",
            )
        };
        let mut provider = resolve(test, &prefix)?;
        if ts {
            provider = resolve(
                &provider,
                &format!("export {{default as {}}} from ", self.owner),
            )?
        }
        let module = parse(f, &provider, l)?;
        fail(
            nodes(&module, &["class", "class_declaration"])
                .iter()
                .any(|n| {
                    name(n) == self.owner
                        && n.parent().is_some_and(|s| {
                            s.kind() == "export_statement"
                                && s.text().starts_with("export default class ")
                        })
                }),
            "default class",
        )?;
        Ok(provider)
    }
    pub(super) fn rust(&mut self, f: &Files, test: &str, t: &SgRoot) -> R<String> {
        let d = toml_edit::Document::parse(text(f, "Cargo.toml")?).map_err(|e| e.to_string())?;
        let root = d.as_table();
        let krate = root
            .get("package")
            .and_then(|p| p.get("name"))
            .and_then(|n| n.as_str())
            .ok_or("crate")?;
        let lib = root
            .get("lib")
            .and_then(|v| v.get("path"))
            .and_then(|v| v.as_str())
            .ok_or("library")?;
        let features = root
            .get("features")
            .and_then(|v| v.get("default"))
            .and_then(|v| v.as_array())
            .ok_or("features")?;
        fail(
            features.iter().any(|x| x.as_str() == Some("std"))
                && root
                    .get("test")
                    .and_then(|v| v.as_array_of_tables())
                    .ok_or("target")?
                    .iter()
                    .any(|t| t.get("path").and_then(|v| v.as_str()) == Some(test)),
            "features or tests",
        )?;
        fail(
            statements(t, "use_declaration").contains(&format!("use {krate}::{};", self.owner)),
            "unresolved use",
        )?;
        self.add(test, lib.into(), false)?;
        let entry = parse(f, lib, "rust")?;
        let module = one(
            statements(&entry, "use_declaration")
                .into_iter()
                .filter_map(|s| {
                    Some(
                        s.strip_prefix("pub use crate::")?
                            .strip_suffix(&format!("::{};", self.owner))?
                            .to_string(),
                    )
                })
                .collect(),
            "re-export",
        )?;
        let base = lib.rsplit_once('/').ok_or("root")?.0;
        for n in nodes(&entry, &["mod_item"]) {
            if n.text().ends_with(';') {
                self.add(lib, format!("{base}/{}.rs", name(&n)), false)?;
            }
        }
        let p = format!("{base}/{module}.rs");
        fail(self.sources.contains(&p), "unresolved module")?;
        Ok(p)
    }
    pub(super) fn java(&mut self, f: &Files, test: &str, t: &SgRoot) -> R<String> {
        let target = |dir: &str, p: &str| format!("{}/{}.java", dir, p.replace('.', "/"));
        let pkg = package(t)?;
        let p = self.add(
            test,
            target("main", &format!("{pkg}.{}", self.owner)),
            false,
        )?;
        fail(package(&parse(f, &p, "java")?)? == pkg, "wrong package")?;
        let mut done = Set::new();
        while let Some(path) = self
            .tests
            .union(&self.sources)
            .find(|v| !done.contains(*v))
            .cloned()
        {
            done.insert(path.clone());
            let unit = parse(f, &path, "java")?;
            let mut refs = Map::new();
            for s in statements(&unit, "import_declaration") {
                let q = s.trim_start_matches("import ").trim_end_matches(';');
                refs.insert(q.rsplit('.').next().unwrap().to_string(), q.to_string());
                let local = target("main", q);
                if f.contains_key(&local) {
                    self.add(&path, local, false)?;
                } else if q.starts_with("java.") || q.starts_with("junit.") {
                    self.external.insert(q.to_string());
                } else {
                    fail(f.contains_key(&target("tests", q)), "unknown import")?;
                }
            }
            if self.tests.contains(&path) {
                if let Some(s) = statements(&unit, "superclass").first() {
                    let short = s.trim_start_matches("extends ").split('<').next().unwrap();
                    let q = refs
                        .remove(short)
                        .unwrap_or(format!("{}.{short}", package(&unit)?));
                    if !q.starts_with("junit.") {
                        let parent = target("tests", &q);
                        fail(!self.tests.contains(&parent), "cyclic tests")?;
                        self.add(&path, parent, true)?;
                    }
                }
            }
        }
        Ok(p)
    }
    fn script_edges(&mut self, f: &Files, test: &str, pkg: &serde_json::Value) -> R<()> {
        let mut done = Set::new();
        let mut p = test.to_string();
        loop {
            done.insert(p.clone());
            for e in &f
                .get(&p)
                .ok_or("missing dependency")?
                .modules
                .as_ref()
                .ok_or("no module edges")?
                .dependencies
            {
                if let Some(d) = &e.target {
                    self.add(&p, d.clone(), false)?;
                } else if p == test
                    && !e.request.starts_with('.')
                    && ["dependencies", "devDependencies"]
                        .iter()
                        .any(|k| pkg[*k][&e.request].is_string())
                {
                    self.external.insert(e.request.clone());
                } else {
                    return Err(format!(
                        "{p}:{}: unresolved or competing {}",
                        e.line, e.request
                    ));
                }
            }
            let Some(next) = self.sources.difference(&done).next().cloned() else {
                break;
            };
            p = next;
        }
        Ok(())
    }
}

fn package(t: &SgRoot) -> R<String> {
    Ok(one(statements(t, "package_declaration"), "package")?
        .trim_start_matches("package ")
        .trim_end_matches(';')
        .into())
}
