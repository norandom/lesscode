//! Optional import witnesses. These never replace the call resolver's verdict.
use super::{
    edges::Neighborhood,
    index::{site, Index, Site},
    Inventory,
};
use crate::adapters::driver::tree::{walk, SgNode};
use std::collections::{BTreeMap, BTreeSet};

#[derive(Default)]
struct Names {
    imports: BTreeMap<String, BTreeMap<String, Vec<Site>>>,
    blocked: BTreeSet<String>,
    wildcard: bool,
}

fn module(path: &str, relative: &str) -> Option<String> {
    let tail = relative.trim_start_matches('.');
    let dots = relative.len() - tail.len();
    let mut parts = Vec::new();
    if dots > 0 {
        parts = path.split('/').collect();
        if dots >= parts.len() {
            return None;
        }
        parts.truncate(parts.len() - dots);
    }
    parts.extend(tail.split('.').filter(|s| !s.is_empty()));
    Some(parts.join("/"))
}

impl Names {
    fn collect(path: &str, key: &str, root: &SgNode) -> Self {
        let mut names = Self::default();
        for n in walk(root) {
            match n.kind().as_ref() {
                "wildcard_import" => names.wildcard = true,
                "import_statement" | "import_from_statement" => names.record(path, key, &n),
                "function_definition" | "class_definition" | "named_expression" => {
                    if let Some(name) = n.field("name") {
                        names.blocked.insert(name.text().into_owned());
                    }
                }
                "parameters"
                | "assignment"
                | "augmented_assignment"
                | "for_statement"
                | "for_in_clause"
                | "delete_statement" => {
                    let lhs = n.field("left").unwrap_or(n);
                    names.block(&lhs);
                }
                _ => {}
            }
        }
        names
    }

    fn block(&mut self, n: &SgNode) {
        match n.kind().as_ref() {
            "identifier" | "attribute" => {
                self.blocked.insert(n.text().into_owned());
            }
            "subscript" => {
                if let Some(value) = n.field("value") {
                    self.block(&value);
                }
            }
            _ => {
                for child in n.named_children() {
                    self.block(&child);
                }
            }
        }
    }

    fn record(&mut self, path: &str, key: &str, n: &SgNode) {
        let base = n.field("module_name");
        let top = n.parent().is_some_and(|p| p.kind() == "module");
        for item in n.named_children() {
            if base.as_ref().is_some_and(|m| m.range() == item.range()) {
                continue;
            }
            if !matches!(item.kind().as_ref(), "dotted_name" | "aliased_import") {
                continue;
            }
            let original = item
                .field("name")
                .unwrap_or_else(|| item.clone())
                .text()
                .into_owned();
            let first = original.split('.').next().unwrap_or_default();
            let alias = item.field("alias").map(|v| v.text().into_owned());
            let local = alias.as_deref().unwrap_or(first);
            let origin = if let Some(parent) = &base {
                module(key, &parent.text()).map(|p| format!("{p}/{original}"))
            } else if alias.is_some() {
                Some(original.replace('.', "/"))
            } else {
                Some(first.into())
            };
            if let Some(origin) = origin.filter(|_| top) {
                self.imports
                    .entry(local.into())
                    .or_default()
                    .entry(origin)
                    .or_default()
                    .push(site(path, n, &item.text()));
            } else {
                self.blocked.insert(local.into());
            }
        }
    }

    fn unique(&self, name: &str) -> Option<(&str, &[Site])> {
        if self.wildcard || self.blocked.contains(name) {
            return None;
        }
        let candidates = self.imports.get(name)?;
        if candidates.len() != 1 {
            return None;
        }
        candidates
            .first_key_value()
            .map(|(origin, sites)| (origin.as_str(), sites.as_slice()))
    }
}

impl Inventory {
    fn definition(&self, index: &Index, module: &str, name: &str) -> Option<Site> {
        let path = format!("{module}.py");
        let mut targets = index.definitions.iter().filter(|d| {
            d.owner == "<module>" && d.spelling == name && self.files[&d.file].module_path == path
        });
        let first = targets.next()?;
        targets.next().is_none().then(|| first.clone())
    }

    /// Keep a link only if the import chain ends at this exact top-level declaration.
    pub fn explain(&self, index: &Index, seed: &Site, view: &mut Neighborhood) -> Vec<Site> {
        let mut exports = Vec::new();
        if seed.owner != "<module>" {
            return exports;
        }
        let module = self.files[&seed.file].module_path.trim_end_matches(".py");
        let wanted = format!("{module}/{}", seed.spelling);
        let mut names = BTreeMap::new();
        let mut packages = BTreeMap::new();
        for (path, tree) in &index.trees {
            let key = &self.files[path].module_path;
            let file = Names::collect(path, key, &tree.root());
            if let Some(pkg) = key.strip_suffix("/__init__.py") {
                if let Some((origin, sites)) = file.unique(&seed.spelling) {
                    if origin == wanted {
                        exports.extend_from_slice(sites);
                    }
                }
                packages.insert(pkg, path);
            }
            names.insert(path.clone(), file);
        }
        if index
            .definitions
            .iter()
            .filter(|d| d.file == seed.file && d.owner == "<module>" && d.spelling == seed.spelling)
            .count()
            != 1
        {
            return exports;
        }
        for edge in std::mem::take(&mut view.alternatives) {
            let mut edge = edge;
            let call = &edge.call;
            let evidence = witness(call, &names, &packages);
            if let Some((destination, links)) = evidence.filter(|_| edge.target.is_none()) {
                edge.evidence = links;
                if destination != module {
                    edge.target = self.definition(index, &destination, &seed.spelling);
                    view.alternatives.push(edge);
                    continue;
                }
                edge.target = Some(seed.clone());
                if self.files[&call.file].role == "test" {
                    view.direct_tests.push(edge);
                } else {
                    view.incoming.push(edge);
                }
            } else {
                view.alternatives.push(edge);
            }
        }
        view.incoming.sort_by(|a, b| a.call.cmp(&b.call));
        view.direct_tests.sort_by(|a, b| a.call.cmp(&b.call));
        exports
    }
}

fn witness(
    call: &Site,
    names: &BTreeMap<String, Names>,
    packages: &BTreeMap<&str, &String>,
) -> Option<(String, Vec<Site>)> {
    let file = &names[&call.file];
    let (local, attr) = match call.spelling.split_once('.') {
        Some((receiver, attr)) if !attr.contains('.') => (receiver, Some(attr)),
        Some(_) => return None,
        None => (call.spelling.as_str(), None),
    };
    let (origin, sites) = file.unique(local)?;
    if sites.iter().any(|s| s.line >= call.line) || file.blocked.contains(&call.spelling) {
        return None;
    }
    let mut links = sites.to_vec();
    let destination;
    if let Some(member) = attr {
        if let Some(path) = packages.get(origin) {
            let (export, at) = names[*path].unique(member)?;
            let (base, symbol) = export.rsplit_once('/')?;
            if symbol != member {
                return None;
            }
            destination = base;
            links.extend_from_slice(at);
        } else {
            destination = origin;
            if let Some((parent, child)) = origin.rsplit_once('/') {
                let package = &names[*packages.get(parent)?];
                if package.wildcard
                    || package.blocked.contains(child)
                    || package.imports.contains_key(child)
                {
                    return None;
                }
            }
        }
    } else {
        let (base, symbol) = origin.rsplit_once('/')?;
        if symbol != local {
            return None;
        }
        destination = base;
    }
    Some((destination.into(), links))
}
