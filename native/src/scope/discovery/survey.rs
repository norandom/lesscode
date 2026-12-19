//! Extended read-only discovery. Keep the legacy Python inventory and schema separate.
use super::{
    inventory::{self, Inventory},
    leads,
    traversal::{self, Graph, Index},
    validate_path,
};
use crate::adapters::driver::{calls::calls_among, registry::embedded};
use serde_json::{json, Value};
use std::collections::{BTreeMap, BTreeSet};

const TOTAL: usize = 512;
const PER_ROOT: usize = 256;

pub struct Search<'a> {
    pub language: &'a str,
    pub sources: &'a [String],
    pub tests: &'a [String],
    pub references: &'a [String],
}

#[derive(Default)]
struct Population {
    index: Index,
    omitted: BTreeMap<String, String>,
    tests: BTreeSet<String>,
    sources: BTreeSet<String>,
    supporting: BTreeSet<String>,
    counts: BTreeMap<String, usize>,
}

fn under(path: &str, roots: &[String]) -> Option<String> {
    roots
        .iter()
        .filter(|r| r.as_str() == "." || std::path::Path::new(path).starts_with(r))
        .max_by_key(|r| r.len())
        .cloned()
}

impl Search<'_> {
    fn validate(&self, inventory: &Inventory) -> Result<(), String> {
        for dir in self.sources.iter().chain(self.tests) {
            validate_path(dir, true).map_err(|e| e.to_string())?;
            if !inventory
                .files
                .keys()
                .any(|p| dir == "." || p.starts_with(&format!("{dir}/")))
            {
                return Err(format!("{dir}: missing or empty reviewed root"));
            }
        }
        for reference in self.references {
            if !inventory.files.contains_key(reference) {
                return Err(format!("missing reference: {reference}"));
            }
        }
        Ok(())
    }

    fn population(&self, inventory: &Inventory) -> Result<Population, String> {
        self.validate(inventory)?;
        let pack = embedded(self.language).map_err(|e| e.to_string())?;
        let mut pop = Population::default();
        for (path, file) in &inventory.files {
            if file.roles.contains(&"build or reference") || self.references.contains(path) {
                pop.supporting.insert(path.clone());
            }
            if file.language != Some(self.language) {
                continue;
            }
            let test = under(path, self.tests);
            let source = under(path, self.sources);
            let root = test
                .clone()
                .or(source)
                .or_else(|| self.sources.is_empty().then(|| ".".into()));
            let Some(root) = root else {
                pop.omitted
                    .insert(path.clone(), "outside requested roots".into());
                continue;
            };
            let count = pop.counts.entry(root).or_default();
            if file.roles.contains(&"generated candidate") {
                pop.omitted.insert(
                    path.clone(),
                    "generated candidate, review separately".into(),
                );
                continue;
            }
            if *count >= PER_ROOT || pop.index.len() >= TOTAL {
                pop.omitted.insert(path.clone(), "file limit".into());
                continue;
            }
            *count += 1;
            if test.is_some() || file.roles.contains(&"test") {
                pop.tests.insert(path.clone());
            }
            if test.is_none() && (!file.roles.contains(&"test") || file.dialect == "rs") {
                pop.sources.insert(path.clone());
            }
            if let Some(reason) = &file.conflict {
                pop.omitted.insert(path.clone(), reason.clone());
            }
            match leads::collect(pack, path, &file.bytes) {
                Ok(index) => {
                    pop.index.insert(path.clone(), index);
                }
                Err(reason) => {
                    pop.omitted.insert(path.clone(), reason);
                }
            }
        }
        Ok(pop)
    }

    pub fn discover(
        &self,
        inventory: &Inventory,
        path: &str,
        name: &str,
        line: Option<usize>,
    ) -> Result<Value, String> {
        inventory.select(path, self.language)?;
        let pop = self.population(inventory)?;
        if !pop.index.contains_key(path) {
            return Err(format!("{path}: {:?}", pop.omitted.get(path)));
        }
        let seed = traversal::seed(&pop.index, path, name, line)?;
        let graph = Graph::explore(&pop.index, seed.clone(), &pop.tests);
        let (files, measured) = pop.measure(inventory, self.language, &graph)?;
        let scope = inventory::selection::scope_digest(&inventory.snapshot, self.language, &files);
        let truncated = pop.truncated(&graph);
        let test_gap = graph.direct_tests.is_empty() && graph.indirect_tests.is_empty();
        let incomplete =
            files.is_empty() || files.iter().any(|f| pop.omitted.contains_key(f)) || truncated;
        let bindings = crate::adapters::binding::resolve(
            self.language,
            inventory,
            &pop.index,
            &graph,
            &pop.tests,
            truncated || !pop.omitted.is_empty(),
        )?;
        Ok(json!({
            "bindings":bindings,
            "receipt":"responsibility-discovery-v2","language":self.language,
            "root":inventory.root,"snapshot":inventory.snapshot,"pack_sha256":measured.pack_sha256,
            "source_roots":self.sources,"test_roots":self.tests,
            "visited":pop.index.keys().collect::<Vec<_>>(),"counts":pop.counts,
            "exclusions":inventory.exclusions,"omissions":pop.omitted,
            "limits":{"files":TOTAL,"files_per_root":PER_ROOT,"references_per_file":4096,"edges":8192},
            "truncated":truncated,"complete":false,"review_required":true,
            "seed":seed,"leads":pop.index,"graph":graph,
            "test_gap":test_gap.then(||format!("{path}: no test lead for {name}")),
            "source_files":files,"tests":pop.tests,"supporting":pop.supporting,
            "scope_sha256":(!incomplete).then_some(scope),"measurement":measured
        }))
    }
}

impl Population {
    fn truncated(&self, graph: &Graph) -> bool {
        graph.truncated
            || self.index.values().any(|l| l.truncated)
            || self.omitted.values().any(|r| r == "file limit")
    }

    fn measure(
        &self,
        inventory: &Inventory,
        language: &str,
        graph: &Graph,
    ) -> Result<(BTreeSet<String>, crate::adapters::driver::calls::ScopeCalls), String> {
        let files: BTreeSet<_> = graph
            .order
            .iter()
            .map(|id| id.0.clone())
            .filter(|f| self.sources.contains(f))
            .collect();
        let texts: Vec<_> = files
            .iter()
            .map(|p| {
                let text =
                    std::str::from_utf8(&inventory.files[p].bytes).map_err(|e| e.to_string())?;
                Ok::<_, String>((p.clone(), text.to_owned()))
            })
            .collect::<Result<_, _>>()?;
        let pack = embedded(language).map_err(|e| e.to_string())?;
        let measured = calls_among(pack, &inventory.root, &texts)?;

        Ok((files, measured))
    }
}
